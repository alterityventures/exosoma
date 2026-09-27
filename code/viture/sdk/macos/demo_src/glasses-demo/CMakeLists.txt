# raylib is expected as a git submodule under external/raylib.
set(RAYLIB_SOURCE_DIR "${CMAKE_SOURCE_DIR}/external/raylib")
if(NOT EXISTS "${RAYLIB_SOURCE_DIR}/CMakeLists.txt")
    message(FATAL_ERROR
        "Missing raylib submodule at external/raylib.\n"
        "Run: git submodule update --init --recursive external/raylib")
endif()

# Suppress raylib's own example and game targets
set(BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(BUILD_GAMES    OFF CACHE BOOL "" FORCE)

add_subdirectory("${RAYLIB_SOURCE_DIR}" "${CMAKE_BINARY_DIR}/external/raylib")

if(APPLE)
    add_executable(glasses-demo MACOSX_BUNDLE main.cpp device_enum.cpp macos/camera_permission.mm)
    set_source_files_properties(macos/camera_permission.mm
        PROPERTIES COMPILE_FLAGS "-fobjc-arc")
    set_target_properties(glasses-demo PROPERTIES
        MACOSX_BUNDLE_INFO_PLIST "${CMAKE_CURRENT_SOURCE_DIR}/macos/Info.plist"
        INSTALL_RPATH            "@executable_path/../Frameworks"
        BUILD_WITH_INSTALL_RPATH ON
    )
    target_link_libraries(glasses-demo PRIVATE "-framework AVFoundation")
else()
    add_executable(glasses-demo main.cpp device_enum.cpp)
    if(UNIX)
        set_target_properties(glasses-demo PROPERTIES
            INSTALL_RPATH  "$ORIGIN"
            BUILD_WITH_INSTALL_RPATH ON
        )
    endif()
endif()

target_link_libraries(glasses-demo PRIVATE glasses raylib)

# hidapi target name differs by platform
if(UNIX AND NOT APPLE)
    target_link_libraries(glasses-demo PRIVATE hidapi-libusb)
else()
    target_link_libraries(glasses-demo PRIVATE hidapi)
endif()
