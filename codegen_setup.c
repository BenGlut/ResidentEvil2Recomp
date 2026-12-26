/* Title config for psxrecomp/host/psxrecomp_codegen_host.
 * Wired only when the build opts into -DPSX_SETUP_WIZARD=ON. */

#include "codegen_setup.h"

#include "psxrecomp_codegen_host.h"

/* Two programs, one per disc, from one project (CMakeLists.txt): codegen_setup_claire.c sets RE2_DISC to 2 and includes this file. */
#ifndef RE2_DISC
#define RE2_DISC 1
#endif

static const PsxrecompCodegenHostConfig kCodegenConfig = {
#if RE2_DISC == 2
    .display_name = "Resident Evil 2 - Claire",
    .seed_cfg_relpath = "Resident_Evil_2_Claire.game.toml",
    .game_toml_relpath = "Resident_Evil_2_Claire.game.toml",
    .gen_marker_relpath = "generated-disc2/SLES_109.73_dispatch.c",
    .cmake_target = "psx-runtime-claire",
    .exe_basename = "Resident_Evil_2_Claire",
#else
    .display_name = "Resident Evil 2 - Leon",
    .seed_cfg_relpath = "game.toml",
    .game_toml_relpath = "game.toml",
    .gen_marker_relpath = "generated/SLES_009.73_dispatch.c",
    .cmake_target = "psx-runtime",
    .exe_basename = "Resident_Evil_2_Leon",
#endif
    .project_root_env = "RESIDENT_EVIL_2_PROJECT_ROOT",
    .build_dir_env = "RESIDENT_EVIL_2_BUILD_DIR",
    .force_setup_env = "RESIDENT_EVIL_2_FORCE_SETUP",
    .psxrecomp_cli_relpath = "psxrecomp/psxrecomp_cli.py",
    .build_dir_name = "build-release",
    .prepare_note =
        "Uses your legal disc with the local psxrecomp SDK to generate "
        "BIOS + game C, then cmake --build. The product lives under "
        "build-release/; reopening this setup exe forwards there.",
    .prepare_note_windows =
        "Uses your legal disc with the local psxrecomp SDK to generate "
        "BIOS + game C, then quits and rebuilds via a helper. Afterward, "
        "this setup exe forwards to build-release/ (bios, mods, settings).",
    .prepare_note_no_cmake =
        "Uses your legal disc with the local psxrecomp SDK to generate "
        "BIOS + game C. Rebuild into build-release/, then relaunch this "
        "setup exe (it forwards to the product build).",
};

void psx_game_codegen_setup_apply(RecompLauncherCGameInfo* gi) {
    psxrecomp_codegen_host_apply(gi, &kCodegenConfig);
}

void psx_game_codegen_relaunch_or_exit(const char* disc_path) {
    psxrecomp_codegen_host_relaunch_or_exit(disc_path);
}

void psx_game_codegen_forward_if_built(int argc, char** argv) {
    psxrecomp_codegen_host_forward_if_built(&kCodegenConfig, argc, argv);
}

