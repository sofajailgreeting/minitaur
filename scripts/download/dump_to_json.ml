open Printf

module Visited = Hashtbl.Make(struct
  type t = Obj.t
  let equal = (==)
  let hash = Hashtbl.hash
end)

let json_escape s =
  let b = Buffer.create (String.length s) in
  String.iter (function
    | '"'  -> Buffer.add_string b "\\\""
    | '\\' -> Buffer.add_string b "\\\\"
    | '\n' -> Buffer.add_string b "\\n"
    | '\r' -> Buffer.add_string b "\\r"
    | '\t' -> Buffer.add_string b "\\t"
    | c when Char.code c < 32 -> ()
    | c -> Buffer.add_char b c
  ) s;
  Buffer.contents b

let dump_safe v =
  (* [on_stack] tracks only the values currently being unfolded along the
     current recursion path, so we collapse genuine cycles without
     mistaking benign DAG sharing (repeated sign-catalog objects, repeated
     empty-cell placeholders, etc.) for a cycle. A single global "ever
     visited" table previously nuked every second reference to any shared
     value anywhere in the whole document set to "<shared>", destroying
     almost all of the corpus. *)
  let on_stack = Visited.create 1_000 in

  let rec aux depth v =
    if depth > 200 then `String "<depth-limit>"
    else
      let o = Obj.repr v in

      if Obj.is_int o then
        `Int (Obj.obj o : int)
      else if Visited.mem on_stack o then
        `String "<cycle>"
      else begin
        Visited.add on_stack o ();

        let result =
          match Obj.tag o with
          | 0 ->
              let n = Obj.size o in
              `List (List.init n (fun i ->
                aux (depth + 1) (Obj.obj (Obj.field o i))
              ))
          | 252 ->
              `String (Obj.obj o : string)
          | 253 ->
              `Float (Obj.obj o : float)
          | _ ->
              `String (Printf.sprintf "<tag %d>" (Obj.tag o))
        in
        Visited.remove on_stack o;
        result
      end
  in
  aux 0 v

let rec json = function
  | `Int i ->
      string_of_int i

  | `Float f ->
      Printf.sprintf "%.6f" f
      (* fixes 6. → 6.000000 *)

  | `String s ->
      Printf.sprintf "\"%s\"" (json_escape s)
      (* fixes invalid \ escapes *)

  | `List xs ->
      "[" ^ String.concat "," (List.map json xs) ^ "]"

  | `Unknown t ->
      Printf.sprintf "\"<unknown tag %d>\"" t

let load path =
  let ic = open_in_bin path in
  let v = Marshal.from_channel ic in
  close_in ic;
  v

let rec find_docs v =
  let o = Obj.repr v in
  if Obj.is_int o then None
  else if Obj.tag o = 0 && Obj.size o > 0 then
    let first = Obj.field o 0 in
    if Obj.is_int first then None
    else
      try
        let (_id, _name, _payload) = Obj.obj first in
        Some v
      with _ ->
        let rec loop i =
          if i >= Obj.size o then None
          else
            match find_docs (Obj.obj (Obj.field o i)) with
            | Some x -> Some x
            | None -> loop (i + 1)
        in
        loop 0
  else None

let () =
  let data = load "sigla_data.marshal" in
  match find_docs data with
  | Some docs ->
      let oc = open_out "sigla_documents_full.json" in
      output_string oc "{ \"documents\": ";
      output_string oc (json (dump_safe docs));
      output_string oc " }";
      close_out oc
  | None ->
      prerr_endline "Document table not found."
