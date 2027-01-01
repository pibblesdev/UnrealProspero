#include "UnrealProspero/Kernel/FileSystem.h"
#include "UnrealProspero/Kernel/Path.h"
#include "UnrealProspero/Kernel/PosixResult.h"
#include "UnrealProspero/Kernel/Result.h"
#include "prx/libkernel/include/Api.hpp"
#include "prx/libkernel/File/include/File.hpp"

namespace UnrealProspero::Kernel
{
    bool FileSystem::MoveNoReplace(std::string_view source, std::string_view destination)
    {
        const Path sourcePath(source);
        const Path destinationPath(destination);
        if (sceKernelCheckReachability(destinationPath.CStr()) == 0) return false;
        CheckResult(sceKernelRename(sourcePath.CStr(), destinationPath.CStr()), "sceKernelRename");
        return true;
    }
}
