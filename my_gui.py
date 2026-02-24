import shutil
import subprocess

# find the path to python3
path = shutil.which('python3')
print(path)

# print python3 version
subprocess.run(['python3', '--version'])