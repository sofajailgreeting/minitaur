let load filename =
  let ic = open_in_bin filename in
  let v = Marshal.from_channel ic in
  close_in ic;
  v
let inspect label v =
  let o = Obj.repr v in
  Printf.printf "%s: tag=%d size=%d\n"
    label (Obj.tag o) (Obj.size o)

let () =
  print_endline "Loading data...";
  let data = load "sigla_data.marshal" in
  print_endline "Data loaded.";

  inspect "data" data;
  let data0 = Obj.field (Obj.repr data) 0 in
  inspect "data[0]" data0;

  print_endline "Loading signs...";
  let signs = load "sigla_signs.marshal" in
  print_endline "Signs loaded.";

  inspect "signs" signs;
  let signs0 = Obj.field (Obj.repr signs) 0 in
  let signs1 = Obj.field (Obj.repr signs) 1 in
  inspect "signs[0]" signs0;
  inspect "signs[1]" signs1;

  print_endline "DONE."
