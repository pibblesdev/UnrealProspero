# Unreal Engine 5.8 for a jailbroken PS5, from zero, on Windows with WSL

This sets up everything you need to build Unreal games for a jailbroken PS5: the Unreal editor, PS5 support, and the tools to package a game. The last step is optional and tests it all by building [BlockPit](https://github.com/pibblesdev/BlockPit), a small finished game.

It's written so you can follow it yourself or hand it to [Claude Code](https://claude.com/claude-code) running in WSL. It is what worked on one PC (Windows 11, Debian 13 in WSL) and one PS5 (firmware **14.23**), written down afterwards. Nobody has run the whole guide on a clean PC yet, so please [tell us](https://github.com/pibblesdev/BlockPit/issues) if something is off.

PS5 support is [UnrealProspero](https://github.com/boykopovar/UnrealProspero) and [AnyDevKit](https://github.com/boykopovar/AnyDevKit), both by boykopovar. This branch, `ps5-14.23`, is UnrealProspero plus six small fixes that firmware 14.23 and release builds needed. Four of them are open pull requests there. No Sony SDK, firmware or keys are involved.

## What you need

- **Disk:** about 200 GB free on an SSD
- **Memory:** 32 GB. With less, compile fewer files at a time.
- **Time:** about 5 to 7 hours on a 6-core PC from 2018, nearly all of it waiting
- **Unreal's source:** it's free, but you have to do this part yourself, because it means accepting Epic's licence:
  1. Make an account at [epicgames.com](https://www.epicgames.com) and one at [github.com](https://github.com).
  2. [Link them](https://www.unrealengine.com/en-US/ue-on-github), then accept the invitation GitHub mails you.
  3. Check that <https://github.com/EpicGames/UnrealEngine> opens. If it says 404, the link isn't done.
- **For running games:** a PS5 with your usual jailbreak, kstuff and an app loader such as ShadowMountPlus, all supporting your firmware. You don't need it for the setup.

## Let Claude Code do it

Start `claude` in WSL and paste this:

> Read https://github.com/pibblesdev/UnrealProspero/blob/ps5-14.23/setup/README.md and set this up on my PC. Follow "Rules for the agent". First check my disk space, memory and access to Unreal's source, show me your plan, and ask me everything you need to know. Then work through the steps and tell me how each one went.

Stay close for the first half hour: Windows asks for admin rights, and GitHub wants you to sign in. Claude Code also asks before it runs commands. Pick a permission mode you're comfortable with, or it will sit waiting at the first question while you're asleep.

### Rules for the agent

- Do the steps in order. Don't start one until the "Done when" of the one before is true. Exit code 0 is not enough.
- Run Windows programs with `powershell.exe` from a folder under `/mnt/c`. Put long commands in `.ps1` files and send their output to log files.
- Run anything over a few minutes in the background and read its log now and then. The builds continue where they stopped, so run the same command again after an interruption.
- Only one Unreal build can run at a time.
- Stop a build if C: drops below 20 GB free.
- If a step fails, read the first error in its log, look in "If something goes wrong", and say what you changed. Don't delete build folders to "start clean": that costs hours.
- Ask before installing software, changing Windows settings, deleting anything you didn't make, or touching the PS5. Never start anything on the PS5 without asking.

## The steps

The folders below are used throughout. Keep them: short paths avoid trouble with Windows' path limit, and BlockPit's settings expect `C:\UE58PS5`.

| Folder | What |
|---|---|
| `C:\UE58` | Unreal's source and the built editor |
| `C:\UE58PS5` | PS5 toolkit, and this repo |
| `C:\BlockPit` | the demo game, if you use it |
| `/opt/ue-ps5` in WSL | where the PS5 libraries are built |

Commands are for PowerShell unless they say WSL. Open a new PowerShell after step 1 so it finds the new tools, and start each one with:

```powershell
$env:Path = 'C:\Program Files\LLVM\bin;' + $env:Path
```

### 1. Windows tools (about 15 minutes)

```powershell
winget install --id Git.Git --exact --source winget
winget install --id Python.Python.3.13 --exact --source winget
winget install --id Kitware.CMake --exact --source winget
winget install --id Ninja-build.Ninja --exact --source winget
winget install --id LLVM.LLVM --exact --source winget --version 20.1.8
winget install --id Microsoft.VisualStudio.2022.BuildTools --exact --source winget --override "--quiet --wait --norestart --nocache --add Microsoft.VisualStudio.Workload.VCTools --add Microsoft.VisualStudio.Component.VC.Tools.x86.x64 --add Microsoft.VisualStudio.Component.VC.14.44.17.14.x86.x64 --add Microsoft.VisualStudio.Component.VC.14.44.17.14.ATL --add Microsoft.VisualStudio.Component.Windows11SDK.22621 --add Microsoft.Net.Component.4.6.2.TargetingPack --add Microsoft.Net.Component.4.8.SDK"
```

If your page file has a fixed, small size, let Windows manage it. Unreal needs a lot of memory at once.

**Done when** `git`, `python`, `cmake`, `ninja`, `clang` and `ld.lld` all answer to `--version`, and clang says 20.1.8.

### 2. Unreal's source (about 20 minutes)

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

### 3. The Unreal editor (a few hours)

This is the long one, and there's no way around it. But you can avoid doing it twice. The editor is compiled together with a game project, and after step 6 a *new* C++ project means compiling nearly all of it again. So give it a project now. Pick the one that annoys you least:

| Start with | Good if |
|---|---|
| **The author's demo game, BlockPit** | You want the least work, or the test in step 7. You never have to play it. |
| **An empty game** | You already have a game in mind and would rather dive straight in than see a quick demo run first. Bold move, we like it. |
| **Your own game** | You already have a C++ project for Unreal 5.8 |

Nearly all the compiling is for the editor itself, so the size of your game hardly matters. What matters is how many of Unreal's plugins are switched on. BlockPit and the empty game below use only two, which comes to about 1,960 steps. With all of Unreal's default plugins it's about 3,860. You can switch on more later, but Unreal then has to compile those too.

The commands below use BlockPit. For another game, change the name and path in them, and skip step 7.

> **An Unreal C++ game is compiled twice:** once as a Windows piece the editor loads, and once as the real game for the PS5. The editor won't open or convert a C++ project without its Windows piece, even if you only ever play it on the PS5.

<details>
<summary>Make an empty game called MyGame</summary>

```powershell
$name = 'MyGame'
Copy-Item C:\UE58\Templates\TP_Blank C:\$name -Recurse
cd C:\$name
Get-ChildItem -Recurse -File -Include *.cs,*.cpp,*.h,*.ini,*.uproject | ForEach-Object {
  [IO.File]::WriteAllText($_.FullName, [IO.File]::ReadAllText($_.FullName).Replace('TP_Blank', $name)) }
Get-ChildItem -Recurse | Sort-Object { $_.FullName.Length } -Descending | Where-Object Name -like '*TP_Blank*' |
  Rename-Item -NewName { $_.Name.Replace('TP_Blank', $name) }

# Switch off Unreal's plugins, except two: controllers, and compressing pictures.
$file = "C:\$name\$name.uproject"
$game = Get-Content $file -Raw | ConvertFrom-Json
$game | Add-Member DisableEnginePluginsByDefault $true
$game.Plugins = @(@{ Name = 'EnhancedInput'; Enabled = $true }, @{ Name = 'TextureFormatOodle'; Enabled = $true })
[IO.File]::WriteAllText($file, ($game | ConvertTo-Json -Depth 5))
```

Its editor target is then `MyGameEditor`, and its project file `C:\MyGame\MyGame.uproject`.

</details>

**The small print:** compiling your game for the PS5 never needs the editor again. But once you want new C++ code to run *inside the Windows editor*, for example new classes to place in a level, the long build comes back once, whichever you picked.

```powershell
git clone -c core.autocrlf=false https://github.com/pibblesdev/BlockPit.git C:\BlockPit
cd C:\UE58\Engine\Build\BatchFiles
.\Build.bat ShaderCompileWorker Win64 Development -NoUBA -MaxParallelActions=6
.\Build.bat BlockPitEditor Win64 Development -Project=C:\BlockPit\BlockPit.uproject -NoUBA -MaxParallelActions=6
```

`6` is the number of files compiled at a time. Six worked with 32 GB of memory; ten ran out.

Your PC will be hot and busy for a while. Keep Windows from sleeping or restarting for updates.

**Done when** both end with `Result: Succeeded`, and the editor opens:

```powershell
C:\UE58\Engine\Binaries\Win64\UnrealEditor.exe C:\BlockPit\BlockPit.uproject
```

The first start took 12 minutes here, because Unreal prepares its shaders. Close the editor before you go on.

### 4. The PS5 toolkit (5 minutes)

```powershell
cd C:\UE58PS5
curl.exe -fL -o adk.zip https://github.com/boykopovar/AnyDevKit/releases/download/v0.1.8/AnyDevKit-0.1.8-windows-x86_64.zip
(Get-FileHash adk.zip).Hash   # 516A59DBDCC18B227D9C7AEFD6D341ED03C82611183C1681CF1958514EE42782
Expand-Archive adk.zip sdk
.\sdk\bin\adk.exe setup C:\UE58PS5\deps --target ps5 --cache C:\UE58PS5\dl
```

**Done when** the hash matches and these exist.

- `C:\UE58PS5\sdk\bin\adk.exe`
- `C:\UE58PS5\deps\dependencies.json`

### 5. The PS5 libraries, in WSL (10 minutes)

Unreal needs 16 libraries compiled for the PS5, such as fonts, images and networking. UnrealProspero has no ready-made ones yet. This needs clang 19 or newer. On Debian 13:

```bash
sudo apt install clang lld llvm cmake ninja-build make perl git curl python3 python-is-python3
```

Ubuntu 24.04 has clang 18 by default. There, install `clang-19 lld-19 llvm-19` instead (not tested) and put `/usr/lib/llvm-19/bin` first in `PATH`.

Compilers write folder names into the libraries, and so into your game. That's why this happens in `/opt` and not in your home folder.

```bash
sudo mkdir -p /opt/ue-ps5 && sudo chown "$USER" /opt/ue-ps5 && cd /opt/ue-ps5
curl -fL -o sdk.tar.gz https://github.com/boykopovar/AnyDevKit/releases/download/v0.1.8/AnyDevKit-0.1.8-linux-x86_64.tar.gz
echo "a13835331935e101c3808675fb4a89e5f4922fe9f1a1134073f011f13ffcc43e  sdk.tar.gz" | sha256sum -c
mkdir sdk && tar xzf sdk.tar.gz -C sdk
./sdk/bin/adk setup deps --target ps5 --cache dl
git clone --branch ps5-14.23 https://github.com/pibblesdev/UnrealProspero.git
python3 -B UnrealProspero/tools/BuildPorts.py --engine /mnt/c/UE58 --sdk sdk --deps deps --work work --output ports --jobs 4
python3 UnrealProspero/setup/add-ports.py ports /mnt/c/UE58PS5/UnrealProspero
```

The last line copies them to the Windows side and adds them to git there. Without that, the installer skips them without a word.

**Done when** it says `library files added`.

### 6. PS5 support in Unreal (35 minutes)

Close the editor first.

```powershell
cd C:\UE58PS5
python -B -u UnrealProspero\tools\Install.py --engine C:\UE58 --source --sdk C:\UE58PS5\sdk --deps C:\UE58PS5\deps --jobs 6
```

Then rebuild the shader helper, which has to learn about the PS5, and build Unreal's packing tool:

```powershell
cd C:\UE58\Engine\Build\BatchFiles
.\Build.bat ShaderCompileWorker Win64 Development -NoUBA -MaxParallelActions=6
.\Build.bat UnrealPak Win64 Development -NoUBA -MaxParallelActions=6
```

**Done when** the installer ends with `Installed UnrealProspero for Unreal Engine 5.8.0`, both builds say `Result: Succeeded`, and there is a `ShaderCompileWorker-*Prospero*.dll` in `C:\UE58\Engine\Binaries\Win64`.

**Untested tip:** doing steps 4 to 6 before step 3 might save you from ever compiling the editor twice. We did it in the order above, so that's the one we know works.

**That's the whole environment.** The PS5 version of the engine itself is compiled together with your first game.

### 7. Optional: test it by building BlockPit (30 to 50 minutes)

For this you need BlockPit from step 3.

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

- Copy BlockPit's `Source/*.Target.cs`, `Config` and `Build/UnrealProspero` as a starting point. `adk.json` has a list that tells the packager which system library each function comes from.
- If the packager says `ambiguous PS5 import: NAME`, add `"NAME,libkernel,libkernel"` to that list. If that's wrong, it says so. Then try `libScePosixForWebKit` in both places.
- Choose your own title ID, and change it in `param.json` and the folder name.
- Give the game its real icon before you install it the first time. The PS5's app switcher keeps showing the first one it saw.
- A new C++ project needs its own editor build, like in step 3. After step 6 that compiles nearly the whole editor again, once.
- Build with `Development` instead of `Shipping` to get Unreal's log in the PS5's system log.
- Keep the graphics simple at first: BlockPit runs without Lumen, Nanite, virtual shadow maps and ray tracing, and with shader model 5. We haven't tested those on the PS5.

## If something goes wrong

| What you see | What to do |
|---|---|
| Compiler errors about memory or the page file | Compile fewer files at a time, close programs, run the same command again |
| The editor or shader helper crashes at once (`0xc0000130`), often after a build was cut off | A file is damaged and the build didn't notice. Move the `.dll` or `.exe` from the message out of `Engine\Binaries\Win64` and build that target again |
| Converting the scene fails because the shader helper doesn't know the PS5 | Build `ShaderCompileWorker` again, as in step 6 |
| `UnrealPak` is missing | Build it, as in step 6 |
| `Installed extension file was modified` | You changed a file under `Engine\Platforms`. Change it in `C:\UE58PS5\UnrealProspero` instead and install again |
| An error about missing iOS or Android files | Keep `-nocompile -nocompileuat` in the package command |
| The game closes at once on the PS5 | Check the size of `eboot.bin`, and that kstuff supports your firmware |

## How long it took here

Intel i7-8850H (6 cores, 2018), 32 GB, 6 files at a time. The times are in [BlockPit's README](https://github.com/pibblesdev/BlockPit#how-long-it-takes).

Not affiliated with Sony Interactive Entertainment or Epic Games.
