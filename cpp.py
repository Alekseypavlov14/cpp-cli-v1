import argparse, os, sys, shutil

# constants for the CLI
# file names for coping
base_template_directory = 'C:/templates/cpp/project/'

# template files
c_make_lists_filename = 'CMakeLists.txt'
c_make_presets_filename = 'CMakePresets.json'

# constants for project structures
src_folder_name = 'src'
build_folder_name = 'build'
binary_folder_name = 'bin'

# initialize parser
parser = argparse.ArgumentParser(
  prog="C++ script tooling",
  description="Unifies C++ project initialization and compilation"
)

# add command positional argument
parser.add_argument('command', help="Specifies the executed command. Choose among init (i), config (cf), build (b), execute (e), run (r) (build+execute), clean (c)")

args = parser.parse_args()

# get arguments
command = args.command

# ========== CLI script ==========
def main():
  # execute command
  if command == 'init' or command == 'i':
    init_project()
  elif command == 'config' or command == 'cf':
    config_project()
  elif command == 'build' or command == 'b':
    build_project()
  elif command == 'execute' or command == 'e':
    execute_project()
  elif command == 'run' or command == 'r':
    run_project()
  elif command == 'clean' or command == 'c':
    clean_project()
  else:
    print_red('Invalid command. Choose among: init, config, build, execute, run (build+execute), clean')

# ========== commands ==========
def init_project():
  # configure project
  config_project()

  # compose src folder
  try:
    # create src folder if it is not created
    if not os.path.exists(os.path.join(os.getcwd(), src_folder_name)):
      create_folder(src_folder_name)

    # if src is empty, copy predefined project template 
    if is_folder_empty(src_folder_name):
      copy_folder(os.path.join(base_template_directory, src_folder_name), os.path.join(os.getcwd(), src_folder_name))

  except:
    # notify if something is wrong
    print_yellow(f'Error during copying /{src_folder_name} folder, you can create it by yourself')

  # define clang preset
  execute_command(f'cmake --preset {get_project_name()}')

  # finish init
  print_green('Your project is initialized!')

def config_project():
  # get template files content
  try:
    c_make_lists_template = read_file(os.path.join(base_template_directory, c_make_lists_filename))
    c_make_presets_template = read_file(os.path.join(base_template_directory, c_make_presets_filename))
  except:
    print_red(f'Template files are not found in {base_template_directory}')
    sys.exit(1)

  # fill placeholders
  try:
    c_make_lists_template = update_content(c_make_lists_template, r'{{PROJECT}}', get_project_name())
    c_make_lists_template = update_content(c_make_lists_template, r'{{SOURCE_FOLDER}}', src_folder_name)
    c_make_lists_template = update_content(c_make_lists_template, r'{{BUILD_FOLDER}}', build_folder_name)
    c_make_lists_template = update_content(c_make_lists_template, r'{{BINARY_FOLDER}}', binary_folder_name)

    c_make_presets_template = update_content(c_make_presets_template, r'{{PROJECT}}', get_project_name())
    c_make_presets_template = update_content(c_make_presets_template, r'{{SOURCE_FOLDER}}', src_folder_name)
    c_make_presets_template = update_content(c_make_presets_template, r'{{BUILD_FOLDER}}', build_folder_name)
    c_make_presets_template = update_content(c_make_presets_template, r'{{BINARY_FOLDER}}', binary_folder_name)
  except:
    print_red(r'Template files do not contain {{PROJECT}} placeholder')
    exit(1)

  # add files
  try:
    write_file(os.path.join(os.getcwd(), c_make_lists_filename), c_make_lists_template)
    write_file(os.path.join(os.getcwd(), c_make_presets_filename), c_make_presets_template)
  except:
    print_red(f'Cannot create required files in {os.getcwd()}')
    exit(1)

def build_project():
  # create build folder if it is not created yet
  if not os.path.exists(os.path.join(os.getcwd(), build_folder_name)):
    create_folder(build_folder_name)

  # update preset
  execute_command(f'cmake --preset {get_project_name()}')

  # build project
  execute_command(f'cmake --build {build_folder_name}')

def execute_project():
  execute_command(f'{binary_folder_name}\{get_project_name()}')

def run_project():
  build_project()
  execute_project()  

def clean_project():
  # delete build and binary folder
  delete_folder(build_folder_name)
  delete_folder(binary_folder_name)

# ========== utils ==========
def execute_command(command: str):
  os.system(command)

def get_project_name() -> str:
  return os.path.basename(os.getcwd())

# file system
def read_file(path: str) -> str:
  with open(path, "r", encoding="utf-8") as file:
    return file.read()
  
def write_file(path: str, content: str) -> None:
  with open(path, "w", encoding="utf-8") as file:
    file.write(content)

def update_content(content: str, placeholder: str, replacer: str) -> None:
  return content.replace(placeholder, replacer)

def create_folder(folder_name: str):
  os.makedirs(os.path.join(os.getcwd(), folder_name), exist_ok=True)

def copy_folder(src: str, dest: str):
  shutil.copytree(src, dest, dirs_exist_ok=True)

def is_folder_empty(folder_name: str) -> bool:
  path = os.path.join(os.getcwd(), folder_name)
  return os.path.isdir(path) and not bool(os.listdir(path))

def delete_folder(folder_name: str):
  shutil.rmtree(os.path.join(os.getcwd(), folder_name))

# output
def print_red(text):
  print(f"\033[31m{text}\033[0m")

def print_yellow(text):
  print(f"\033[33m{text}\033[0m")

def print_green(text):
  print(f"\033[32m{text}\033[0m")

# ========== final setup ==========
main()
