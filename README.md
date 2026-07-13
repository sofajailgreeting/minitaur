# Minitaur

## Usage
An authoritative translation of LinearA? Not quite, minitaur is not an oracle or genie. The goal of this project is to take a unique angle to understanding the language, beginning with an extreme level of restraint that will allow us to analyze the dataset with minimal contextual bias. This will involve a variety of scientific techniques, like structual analysis and hypothesis generation (notebooks 2-9). We will also take a shot at translating the language through some educated guessing techniques, but take this with a grain of salt, as the results cannot be confirmed (notebooks 10+). See the "docs" for more specifics - future releases will refine this section. This is an experiment with the application of machine learning techniques to an unsolved linguistic problem.

## Release Plan
The first release will just be to provide the notebooks (notebooks), with their full analysis. Following releases will involve building a full library of the functions used in the initial notebooks (src/minitaur), and a re-release of the notebooks (notebooks_package_implementation_example) to demonstrate this new library. No promises on a timeline, but the library will be released ASAP. The goal is to make these functions as generalizable as possible - to allow others to create their own notebooks and do deeper analysis on Linear A or other undeciphered languages. Minitaur doesn't pretend to be the ultimate tool to decoding these languages - but hopefully it will provide some incremental improvement to the existing toolset.

## Installation
To install the library, run the following in your virtual environment's terminal: 
pip install git+https://github.com/sofajailgreeting/minitaur.git

## License
The SigLA dataset which this analysis is based on uses the _____ license. As such, the results of this analysis are not for commercial purposes.

## Misc
This is primarily an analysis done in Python - although some scripts used for preparing the dataset used OCaml (unrealeased). The initial plan is not to release the full Linear A dataset with the repo, as the ultimate goal is to make the classes and methods as generalizable as possible -  but that might be changed in the future. Please reach out to minitaur.gh@gmail.com for any private requests or questions.