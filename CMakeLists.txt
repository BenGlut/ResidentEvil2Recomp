# Resident Evil 2 (Europe (PAL), SLES-00973): self-compile setup host on the kit framework.
# The game C comes from the player's own disc (psxrecomp_cli.py generate) and is never committed.
cmake_minimum_required(VERSION 3.20)
set(PSXRECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/psxrecomp" CACHE PATH "Path to psxrecomp")
if(NOT EXISTS "${PSXRECOMP_ROOT}/runtime/runtime.cmake")
    message(FATAL_ERROR "psxrecomp is missing. Run: git submodule update --init --recursive")
endif()

project(Resident_Evil_2 LANGUAGES C CXX)

set(PSX_SETUP_WIZARD ON CACHE BOOL
    "First-run setup wizard + Generate & rebuild in the launcher" FORCE)
# Without this the launcher does not make an HD pack: the switch goes on and nothing happens. Every mod preparer of the game must do without
# window, OpenGL and main-thread services.
set(PSX_LAUNCHER_MOD_COMMIT_WORKER_SAFE ON CACHE BOOL
    "Run mod preparation on the launcher's worker, with progress" FORCE)
include("${PSXRECOMP_ROOT}/runtime/runtime.cmake")

# A program for players leaves out the engine's diagnostic histories: up to 600 MB of memory, filled little by little while the game runs.
# Set after runtime.cmake, whose release mode wants every BIOS translated already, which a setup kit cannot have. For development: -DPSX_BUILD_MODE=quick.
# Same way as the Gran Turismo 2 project's.
if(NOT PSX_BUILD_MODE AND NOT PSX_DEBUG_TOOLS)
    set(PSX_BUILD_MODE release)
endif()

# Two programs from one project, one per disc: Leon (game.toml) and Claire (its config is named after its program, which is how the runtime
# finds it). They share the build folder, the settings and the saves: psxrecomp docs/config_schema.md, "Several programs in one set".
# A player may own one disc, and always builds one program at a time: that build asks for the game's C (PSXRECOMP_REQUIRE_GAME_C), so a program
# whose disc was not read yet is left out of it. With no C at all, both stay, and the framework's own error says what is missing.
file(GLOB _re2_read "${CMAKE_CURRENT_SOURCE_DIR}/generated/*_dispatch.c" "${CMAKE_CURRENT_SOURCE_DIR}/generated-disc2/*_dispatch.c")
# HD textures made from the player's disc (resident-evil-2.hd-textures): it runs tools/assets/re2_hdpack.py with the Python that builds the game.
find_package(Python3 COMPONENTS Interpreter)

function(re2_program target exe title config out boot recipe setup serial)
    if(PSXRECOMP_REQUIRE_GAME_C AND _re2_read AND NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${out}/${boot}_dispatch.c")
        message(STATUS "Resident Evil 2: ${exe} is left out, its disc was not read yet")
        return()
    endif()
    # Code that the game loads later (overlays) is translated ahead of time when the recipe lists it.
    set(_overlays)
    if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${recipe}")
        set(_overlays GAME_OVERLAY_PROFILE "${CMAKE_CURRENT_SOURCE_DIR}/${recipe}" GAME_OVERLAY_STATIC_C "${CMAKE_CURRENT_SOURCE_DIR}/${out}/overlays_static.c")
    endif()
    psxrecomp_add_game_runtime(${target}
        PRELOADED_MODS_DIR "${CMAKE_CURRENT_SOURCE_DIR}/mods/preloaded"
        ENABLE_SETUP_WIZARD
        TCP_DEBUG_RELEASE       # opens no port by itself: only PSX_DEBUG_SERVER=1 or the TCP Debug Server mod, for the tests of a kit
        WINDOW_TITLE "${title}"
        EXE_NAME "${exe}"
        DEFAULT_GAME_CONFIG_PATH "${config}"
        MAX_PLAYERS 1
        APP_ICON "${CMAKE_CURRENT_SOURCE_DIR}/assets/psxrecomp.ico"
        # The overlay entries must stay before CODEGEN_SETUP_SOURCES (multi-value).
        ${_overlays}
        GEN_MARKER "${out}/${boot}_dispatch.c"
        GEN_FULL_GLOB "${out}/${boot}_full_*.c"
        CODEGEN_SETUP_SOURCES "${CMAKE_CURRENT_SOURCE_DIR}/${setup}"
    )
    target_sources(${target} PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/mods/plugins/re2_hd_textures.cpp")
    target_compile_definitions(${target} PRIVATE "RE2_PACK=\"${serial}-dualpass\"" "RE2_PYTHON=\"${Python3_EXECUTABLE}\""
        "RE2_SOURCE_DIR=\"${CMAKE_CURRENT_SOURCE_DIR}\"")
    foreach(_cfg ${config} game_options.toml)
        add_custom_command(TARGET ${target} POST_BUILD
            COMMAND ${CMAKE_COMMAND} -E copy_if_different
                "${CMAKE_CURRENT_SOURCE_DIR}/${_cfg}" "$<TARGET_FILE_DIR:${target}>/${_cfg}"
            VERBATIM)
    endforeach()
endfunction()

re2_program(psx-runtime Resident_Evil_2_Leon "Resident Evil 2 - Leon"
    game.toml generated SLES_009.73 aot/overlays.json codegen_setup.c SLES-00973)
re2_program(psx-runtime-claire Resident_Evil_2_Claire "Resident Evil 2 - Claire"
    Resident_Evil_2_Claire.game.toml generated-disc2 SLES_109.73 aot/overlays-disc2.json codegen_setup_claire.c SLES-10973)
