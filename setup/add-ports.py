# Copies the libraries made by tools/BuildPorts.py into an UnrealProspero checkout, checks them, and adds them to its git index,
# because "Install.py --source" only installs files git knows about. Usage: add-ports.py <ports folder> <UnrealProspero checkout>
import hashlib, json, pathlib, shutil, subprocess, sys

ports, checkout = (pathlib.Path(a).resolve(strict=True) for a in sys.argv[1:3])
files = json.loads((ports / 'PortsManifest.json').read_text())['files']
for name, digest in files.items():
    target = checkout / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ports / name, target)
    if hashlib.sha256(target.read_bytes()).hexdigest() != digest: sys.exit('not copied right: ' + name)
subprocess.run(['git', '-C', str(checkout), '-c', 'core.autocrlf=false', '-c', 'safe.directory=*', 'add', '-f', '--pathspec-from-file=-'],
               input='\n'.join(files) + '\n', text=True, check=True)
print(len(files), 'library files added')
