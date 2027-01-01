# Unreal Engine 5.8 for a jailbroken PS5, from zero, on Windows with WSL

This sets up everything you need to build Unreal games for a jailbroken PS5: the Unreal editor, PS5 support, and the tools to package a game. It ends with building [BlockPit](https://github.com/pibblesdev/BlockPit), a small finished game, so you know it all works. Then you copy BlockPit to start your own.

It's written so you can follow it yourself or hand it to [Claude Code](https://claude.com/claude-code) running in WSL. It is based on what worked on one PC (Windows 11, Debian 13 in WSL) and one PS5 (firmware **14.23**). A Reddit user has since got it working on firmware **13.60**.

> **It works for someone else too.** A Reddit user reported no issues, and had a demo game running in under an hour on a very fast PC. They gave an AI agent the link to this guide and let it do the work. The demo is their own first-person shooter, with a level from Epic's Fab store, and they say it runs at a stable 60+ fps on the PS5. Our own build went in a different order: we built the editor first and added PS5 support afterwards. That works, but then Unreal wanted to compile 3,866 of the editor's 3,914 parts again. This guide adds PS5 support first, which avoids that. Our logs say that's fine: the installer compiled every part of Unreal it needs by itself. About 200 of those parts are compiled again with the editor, in either order, because the installer uses different settings. If you try it, please [tell us](https://github.com/pibblesdev/BlockPit/issues) how it goes, how long it took and what PC you have.

PS5 support is [UnrealProspero](https://github.com/boykopovar/UnrealProspero) and [AnyDevKit](https://github.com/boykopovar/AnyDevKit), both by boykopovar. This branch, `ps5-14.23`, is UnrealProspero plus six small fixes that firmware 14.23 and release builds needed. Four of them are open pull requests there. No Sony SDK, firmware or keys are involved.

## What you need

- **Disk:** about 200 GB free on an SSD
- **Memory:** we had 32 GB. Less should work if you compile fewer files at a time, but it takes longer and we haven't tried it. With 16 GB, start with two or three: change `--jobs 6` in step 5 and `-MaxParallelActions=6` in the build commands after it. If your page file has a fixed, small size, let Windows manage it.
- **Time:** roughly 4 to 5 hours on a 6-core PC from 2018, nearly all of it waiting. That's an estimate from how fast our builds ran. A much faster PC can do it in under an hour, see [how long it took](#how-long-it-took).
- **Unreal's source:** it's free, but you have to do this part yourself, because it means accepting Epic's licence:
  1. Make an account at [epicgames.com](https://www.epicgames.com) and one at [github.com](https://github.com).
  2. [Link them](https://www.unrealengine.com/en-US/ue-on-github), then accept the invitation GitHub mails you.
  3. Check that <https://github.com/EpicGames/UnrealEngine> opens. If it says 404, the link isn't done.
- **For running games:** a PS5 with your usual jailbreak, kstuff and an app loader such as ShadowMountPlus, all supporting your firmware. You don't need it for the setup.

## Let Claude Code do it

Start `claude` in WSL and paste this:

> Read https://github.com/pibblesdev/UnrealProspero/blob/ps5-14.23/setup/README.md and set this up on my PC. Follow "Rules for the agent". First check my disk space, memory and access to Unreal's source, show me your plan, and ask me everything you need to know. Then work through the steps and tell me how each one went.

Stay close for steps 1 to 4, about an hour: Windows asks for admin rights, GitHub wants you to sign in, and WSL asks for your password. The long waits come after that. Claude Code also asks before it runs commands. Pick a permission mode you're comfortable with, or it will sit waiting at the first question while you're asleep.

It doesn't have to be Claude Code. The Reddit user above did it with an agent running an open model.

### Rules for the agent

- Do the steps in order. Don't start one until the "Done when" of the one before is true. Exit code 0 is not enough.
- Run Windows programs with `powershell.exe` from a folder under `/mnt/c`. Put long commands in `.ps1` files and send their output to log files.
- Run anything over a few minutes in the background and read its log now and then. Unreal's builds continue where they stopped, so run the same command again after an interruption.
- Only one Unreal build can run at a time.
- Stop a build if C: drops below 20 GB free.
- If a step fails, read the first error in its log, look in "If something goes wrong", and say what you changed. Don't delete build folders to "start clean", unless a command in this guide does it: that costs hours.
- Ask before installing software, changing Windows settings, deleting anything you didn't make, or touching the PS5. Never start anything on the PS5 without asking.
- When you're done, write a short report: the time for each step, the PC, the number of parallel jobs, the PS5's firmware if it was tested, and anything you did differently from this guide. Offer it to the user to share as [an issue](https://github.com/pibblesdev/BlockPit/issues), and leave out names, file paths and anything else private. Don't post it yourself.

## The steps

| Step | What | Time here |
|---|---|---|
| 1 | Windows tools | 15 minutes |
| 2 | Unreal's source | 20 minutes |
| 3 | The PS5 toolkit | 5 minutes |
| 4 | The PS5 libraries, in WSL | 10 minutes |
| 5 | PS5 support in Unreal | 25 minutes |
| 6 | The Unreal editor | 2 to 3 hours (estimate) |
| 7 | BlockPit for the PS5 | 30 to 50 minutes |

The folders below are used throughout. Keep them: short paths avoid trouble with Windows' path limit, and BlockPit's settings expect `C:\UE58PS5`.

| Folder | What |
|---|---|
| `C:\UE58` | Unreal's source and the built editor |
| `C:\UE58PS5` | PS5 toolkit, and this repo |
| `C:\BlockPit` | the demo game |
| `/opt/ue-ps5` in WSL | where the PS5 libraries are built |

Commands are for PowerShell unless they say WSL. Open a new PowerShell after step 1 so it finds the new tools, and start each one with:

```powershell
$env:Path = 'C:\Program Files\LLVM\bin;' + $env:Path
```

### 1. Windows tools

```powershell
winget install --id Git.Git --exact --source winget
winget install --id Python.Python.3.13 --exact --source winget
winget install --id Kitware.CMake --exact --source winget
winget install --id Ninja-build.Ninja --exact --source winget
winget install --id LLVM.LLVM --exact --source winget --version 20.1.8
winget install --id Microsoft.VisualStudio.2022.BuildTools --exact --source winget --override "--quiet --wait --norestart --nocache --add Microsoft.VisualStudio.Workload.VCTools --add Microsoft.VisualStudio.Component.VC.Tools.x86.x64 --add Microsoft.VisualStudio.Component.VC.14.44.17.14.x86.x64 --add Microsoft.VisualStudio.Component.VC.14.44.17.14.ATL --add Microsoft.VisualStudio.Component.Windows11SDK.22621 --add Microsoft.Net.Component.4.6.2.TargetingPack --add Microsoft.Net.Component.4.8.SDK"
```

**Done when** `git`, `python`, `cmake`, `ninja`, `clang` and `ld.lld` all answer to `--version`, and clang says 20.1.8.

### 2. Unreal's source

It has to be exactly 5.8.0. Git opens a browser window to sign in to GitHub.

```powershell
git -c core.longpaths=true -c core.autocrlf=false clone --depth 1 --single-branch --branch 5.8.0-release https://github.com/EpicGames/UnrealEngine.git C:\UE58
git -C C:\UE58 config core.longpaths true
```

Then this repo, for the list of files you can skip:

```powershell
mkdir C:\UE58PS5
git clone -c core.autocrlf=false --branch ps5-14.23 https://github.com/pibblesdev/UnrealProspero.git C:\UE58PS5\UnrealProspero
```

Now Unreal's ready-made parts. Don't run `Setup.bat`: it downloads everything, over 90 GB unpacked. With the list it's 12 GB to download and 36 GB on disk.

```powershell
cd C:\UE58
$skip = Get-Content C:\UE58PS5\UnrealProspero\setup\deps-exclude.txt
.\Engine\Binaries\DotNET\GitDependencies\win-x64\GitDependencies.exe --threads=8 @skip
```

The list keeps a few Linux files on purpose. The PS5 support is made from them, so don't skip all of Linux.

**Done when** the download ends without errors and both of these exist:

- `Engine\Source\Runtime\OodleDataCompression\Sdks\2.9.16\lib\Linux\liboo2corelinux64.a`
- `Engine\Plugins\Compression\OodleNetwork\Sdks\2.9.16\lib\Linux\liboo2netlinux64.a`

### 3. The PS5 toolkit

```powershell
cd C:\UE58PS5
curl.exe -fL -o adk.zip https://github.com/boykopovar/AnyDevKit/releases/download/v0.1.8/AnyDevKit-0.1.8-windows-x86_64.zip
if ((Get-FileHash adk.zip).Hash -eq '516A59DBDCC18B227D9C7AEFD6D341ED03C82611183C1681CF1958514EE42782') {
  Expand-Archive adk.zip sdk -Force
  .\sdk\bin\adk.exe setup C:\UE58PS5\deps --target ps5 --cache C:\UE58PS5\dl
} else { Write-Error 'adk.zip is not the file we used. Stop here.' }
```

**Done when** there was no error and these exist:

- `C:\UE58PS5\sdk\bin\adk.exe`
- `C:\UE58PS5\deps\dependencies.json`

### 4. The PS5 libraries, in WSL

Unreal needs 16 libraries compiled for the PS5, such as fonts, images and networking. UnrealProspero has no ready-made ones yet. This needs clang 19 or newer. On Debian 13:

```bash
sudo apt install clang lld llvm cmake ninja-build make perl git curl python3 python-is-python3
```

Ubuntu 24.04 has clang 18 by default. There, install `clang-19 lld-19 llvm-19` instead (not tested) and put `/usr/lib/llvm-19/bin` first in `PATH`.

Compilers write folder names into the libraries, and so into your game. That's why this happens in `/opt` and not in your home folder.

First the toolkit, for Linux this time:

```bash
sudo mkdir -p /opt/ue-ps5 && sudo chown "$USER" /opt/ue-ps5 && cd /opt/ue-ps5
curl -fL -o sdk.tar.gz https://github.com/boykopovar/AnyDevKit/releases/download/v0.1.8/AnyDevKit-0.1.8-linux-x86_64.tar.gz
echo "a13835331935e101c3808675fb4a89e5f4922fe9f1a1134073f011f13ffcc43e  sdk.tar.gz" | sha256sum -c && mkdir -p sdk && tar xzf sdk.tar.gz -C sdk
./sdk/bin/adk setup deps --target ps5 --cache dl
git clone --branch ps5-14.23 https://github.com/pibblesdev/UnrealProspero.git
```

Then the libraries. This one can't continue halfway. If it stops, run all of it again:

```bash
cd /opt/ue-ps5 && rm -rf work ports
python3 -B UnrealProspero/tools/BuildPorts.py --engine /mnt/c/UE58 --sdk sdk --deps deps --work work --output ports --jobs 4 \
  && python3 UnrealProspero/setup/add-ports.py ports /mnt/c/UE58PS5/UnrealProspero
```

The last line copies them to the Windows side and adds them to git there. Without that, the installer skips them without a word.

**Done when** it says `library files added`.

### 5. PS5 support in Unreal

This goes in before you compile the editor. The installer builds a few editor parts with its own settings, and after that Unreal wants to compile nearly the whole editor again. So run it first, and you only wait once.

```powershell
cd C:\UE58PS5
python -B -u UnrealProspero\tools\Install.py --engine C:\UE58 --source --sdk C:\UE58PS5\sdk --deps C:\UE58PS5\deps --jobs 6
```

**Done when** it ends with `Installed UnrealProspero for Unreal Engine 5.8.0`.

**If it fails while building `UnrealProsperoHostEditor`:** we don't expect that, so please [tell us](https://github.com/pibblesdev/BlockPit/issues). PS5 support is already in place by then, and step 6 builds the same parts. So go on with step 6, and don't run this step again after it: Unreal would probably want to compile most of the editor again.

### 6. The Unreal editor

This is the long one. Unreal compiles its editor together with a game project, and we use BlockPit for that. (You don't *need* to play it! ;)

```powershell
git clone -c core.autocrlf=false https://github.com/pibblesdev/BlockPit.git C:\BlockPit
cd C:\UE58\Engine\Build\BatchFiles
.\Build.bat ShaderCompileWorker Win64 Development -NoUBA -MaxParallelActions=6
.\Build.bat UnrealPak Win64 Development -NoUBA -MaxParallelActions=6
.\Build.bat BlockPitEditor Win64 Development -Project=C:\BlockPit\BlockPit.uproject -NoUBA -MaxParallelActions=6
```

The first two are small helpers, together about 15 minutes: one prepares shaders, the other packs a game's files. The third is the editor, and Unreal counts its progress like `[12/1957]`. BlockPit keeps that number low by switching off nearly all of Unreal's plugins. With all the default ones it's about 3,900.

`6` is the number of files compiled at a time. Six worked with 32 GB of memory; ten ran out. With 16 GB, start with two or three.

Your PC will be hot and busy for a while. Keep Windows from sleeping or restarting for updates.

**Done when** all three builds end with `Result: Succeeded`, there is a `ShaderCompileWorker-*Prospero*.dll` in `C:\UE58\Engine\Binaries\Win64`, and the editor opens BlockPit:

```powershell
C:\UE58\Engine\Binaries\Win64\UnrealEditor.exe C:\BlockPit\BlockPit.uproject
```

The first start took 12 minutes here, because Unreal prepares its shaders. Close the editor before you go on.

### 7. BlockPit for the PS5

Everything is installed now. This proves that it works. It also compiles the PS5 version of the engine, which every game does for itself.

```powershell
cd C:\UE58\Engine\Build\BatchFiles
.\Build.bat BlockPit AdkPS5 Shipping -Project=C:\BlockPit\BlockPit.uproject -NoUBA -MaxParallelActions=6
.\RunUAT.bat BuildCookRun -project=C:\BlockPit\BlockPit.uproject -platform=AdkPS5 -clientconfig=Shipping -skipbuild -nocompile -nocompileuat -cook -stage -pak -skipiostore -package -unattended -nop4 -utf8output "-cmdline=-dpcvars=g.TimeoutForBlockOnRenderFence=15000"
```

The first line compiles the engine and the game, the second converts the scene and packages it. The setting at the end gives the PS5 more time for slow frames while it loads. The result is the newest folder like this, about 200 MB:

    C:\BlockPit\Intermediate\UnrealProspero\Packaging\<long name>\package\app0

**Done when** the second command says `BUILD SUCCESSFUL` and that folder has an `eboot.bin`.

**On the PS5:** rename a copy of `app0` to `PPSA99590` and put it in `/data/homebrew/`. With FTP, use binary mode. Large uploads can drop, so check that `eboot.bin` has the right size, and give `eboot.bin` and `sce_module/libc.prx` permissions 755. ShadowMountPlus then finds it. Close any other game before you open it.

## Your own game

Start with a copy of BlockPit under your own name. It has the PS5 settings that Unreal's blank template doesn't, and packaging fails without them. Then replace BlockPit's game with yours, piece by piece.

Change the first two lines. The name can only have letters and numbers, and starts with a letter. The ID is four letters and five digits, and has to be different for every game on your PS5.

```powershell
$name = 'MyGame'
$id = 'PPSA99591'
git clone -c core.autocrlf=false https://github.com/pibblesdev/BlockPit.git C:\$name
cd C:\$name
Remove-Item .git -Recurse -Force
Get-ChildItem -Recurse -File -Include *.cs,*.cpp,*.h,*.ini,*.uproject,*.json | ForEach-Object {
  [IO.File]::WriteAllText($_.FullName, [IO.File]::ReadAllText($_.FullName).Replace('BlockPit', $name).Replace('PPSA99590', $id).Replace('99590', $id.Substring(4))) }
Get-ChildItem -Recurse | Sort-Object { $_.FullName.Length } -Descending | Where-Object Name -like '*BlockPit*' |
  Rename-Item -NewName { $_.Name.Replace('BlockPit', $name) }
```

Then build its Windows piece, so the editor can open it. The editor itself is already compiled, so this should take minutes:

```powershell
cd C:\UE58\Engine\Build\BatchFiles
.\Build.bat "${name}Editor" Win64 Development "-Project=C:\$name\$name.uproject" -NoUBA -MaxParallelActions=6
```

For the PS5, use step 7's commands with your game's name instead of `BlockPit`, and your ID as the folder name. The first time, that compiles the PS5 engine again for your game, which took about 17 minutes here. After that only what you changed is compiled.

Good to know:

- **Plugins:** your copy has nearly all of them switched off. Switch on what you need in the `.uproject` file and build the Windows piece again. Unreal compiles only what's new.
- **Graphics:** keep them simple at first. BlockPit runs without Lumen, Nanite, virtual shadow maps and ray tracing, and with shader model 5. We haven't tested those on the PS5.
- **Icon:** give the game its real icon before you install it the first time. The PS5's app switcher keeps showing the first one it saw.
- **Log:** build with `Development` instead of `Shipping` to get Unreal's log in the PS5's system log.
- **`ambiguous PS5 import: NAME`:** the packager needs to know which system library a function comes from. Add `"NAME,libkernel,libkernel"` to the list in `Build/UnrealProspero/adk.json`. If that's wrong, it says so. Then try `libScePosixForWebKit` in both places.
- **Sharing it:** replace BlockPit's music, fonts and pictures, or keep their credits. They're in [BlockPit's README](https://github.com/pibblesdev/BlockPit#credits-and-licences).

## If something goes wrong

| What you see | What to do |
|---|---|
| Compiler errors about memory or the page file | Compile fewer files at a time, close programs, run the same command again |
| `FileExistsError` in step 4 | Something is left from an earlier try. Run the whole second block again, including `rm -rf work ports` |
| The editor or shader helper crashes at once (`0xc0000130`), often after a build was cut off | A file is damaged and the build didn't notice. Move the `.dll` or `.exe` from the message out of `Engine\Binaries\Win64` and build that target again |
| Converting the scene fails because the shader helper doesn't know the PS5 | Build `ShaderCompileWorker` again, as in step 6 |
| `UnrealPak` is missing | Build it, as in step 6 |
| `Installed extension file was modified` | You changed a file under `Engine\Platforms`. Change it in `C:\UE58PS5\UnrealProspero` instead and install again. After that, Unreal probably wants to compile most of the editor again, the next time you build a game's Windows piece |
| An error about missing iOS or Android files | Keep `-nocompile -nocompileuat` in the package command |
| The game closes at once on the PS5 | Check the size of `eboot.bin`, and that kstuff supports your firmware |

**Already built the editor before adding PS5 support?** That works too, and it's how we did it. Just expect Unreal to compile the editor once more, the next time you build a game's Windows piece. With BlockPit's short plugin list that's about 1,960 parts.

## How long it took

| PC | Memory | PS5 firmware | Time |
|---|---|---|---|
| Intel i7-8850H (6 cores, 2018) | 32 GB | 14.23 | 4 to 5 hours (estimate for this order) |
| Intel i9-14900K (24 cores, 2023), RTX 5090 | 128 GB | 13.60 | under 1 hour, reported by a Reddit user who didn't change the number of files at a time |

The first row is our PC, with 6 files at a time. The times we measured are in [BlockPit's README](https://github.com/pibblesdev/BlockPit#how-long-it-takes). They're from our order, and from an editor with all of Unreal's default plugins.

Not affiliated with Sony Interactive Entertainment or Epic Games.
