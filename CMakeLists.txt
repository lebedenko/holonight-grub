# SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

cmake_minimum_required(VERSION 3.20)
project(holonight-grub VERSION 0.1.0 LANGUAGES NONE)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
include(CTest)
add_custom_target(theme ALL
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/scripts/build.py" "${CMAKE_CURRENT_BINARY_DIR}/theme"
    WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
    VERBATIM)
add_custom_target(package-theme
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/scripts/package.py"
        "${CMAKE_CURRENT_BINARY_DIR}/theme" "${CMAKE_CURRENT_SOURCE_DIR}/holonight-grub.tar.gz"
    DEPENDS theme
    VERBATIM)
if(BUILD_TESTING)
    add_test(NAME packaging-installer COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/test_package.py")
    add_test(NAME icon-generation COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/test_icons.py")
    add_test(NAME theme-assets COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/check.py" "${CMAKE_CURRENT_BINARY_DIR}/theme")
endif()
