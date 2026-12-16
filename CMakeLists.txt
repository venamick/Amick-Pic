# SPDX-License-Identifier: GPL-3.0-only
cmake_minimum_required(VERSION 3.21)
project(AmickPic VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_AUTOMOC ON)

include(CTest)

set(AMICKPIC_BUILD_PROFILE "standard" CACHE STRING "standard|full|custom")
option(AMICKPIC_ENABLE_ALL_CODECS "Enable all optional codec gates" OFF)
option(AMICKPIC_ENABLE_HEIF_READ "Enable HEIC/HEIF read" OFF)
option(AMICKPIC_ENABLE_HEIC_ENCODE "Enable HEIC encode" OFF)
option(AMICKPIC_ENABLE_AVIF "Enable AVIF" ON)
option(AMICKPIC_ENABLE_JXL "Enable JPEG XL" OFF)
option(AMICKPIC_ENABLE_RAW "Enable Camera RAW" OFF)
option(AMICKPIC_ENABLE_EXR "Enable OpenEXR" OFF)
option(AMICKPIC_ALLOW_GPL_DEPS "Allow GPL dependencies in this build" OFF)

if(AMICKPIC_BUILD_PROFILE STREQUAL "full")
  set(AMICKPIC_ENABLE_ALL_CODECS ON)
  set(AMICKPIC_ALLOW_GPL_DEPS ON)
endif()

if(AMICKPIC_ENABLE_ALL_CODECS)
  set(AMICKPIC_ENABLE_HEIF_READ ON)
  set(AMICKPIC_ENABLE_HEIC_ENCODE ON)
  set(AMICKPIC_ENABLE_AVIF ON)
  set(AMICKPIC_ENABLE_JXL ON)
  set(AMICKPIC_ENABLE_RAW ON)
  set(AMICKPIC_ENABLE_EXR ON)
endif()

find_package(Qt6 6.8 REQUIRED COMPONENTS Core Gui Svg Widgets)
find_package(ZLIB REQUIRED)
if(BUILD_TESTING)
  find_package(Qt6 6.8 REQUIRED COMPONENTS Test)
endif()

set(AMICKPIC_WITH_HEIF 0)
set(AMICKPIC_WITH_AVIF 0)
set(AMICKPIC_WITH_JXL 0)
set(AMICKPIC_WITH_RAW 0)
set(AMICKPIC_WITH_EXR 0)

add_library(amickpic_core STATIC
  src/core/format_catalog.cpp
  src/core/svg_sanitizer.cpp
  src/core/image_io.cpp
  src/core/metadata.cpp
  src/core/conversion.cpp
  src/core/batch.cpp
  src/core/presets.cpp
  src/codecs/optional_codecs.cpp
)
target_include_directories(amickpic_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/src)
target_link_libraries(amickpic_core PUBLIC Qt6::Core Qt6::Gui Qt6::Svg ZLIB::ZLIB)

if(AMICKPIC_ENABLE_HEIF_READ OR AMICKPIC_ENABLE_HEIC_ENCODE)
  find_package(libheif CONFIG REQUIRED)
  target_link_libraries(amickpic_core PUBLIC heif)
  set(AMICKPIC_WITH_HEIF 1)
endif()

if(AMICKPIC_ENABLE_AVIF)
  find_package(libavif CONFIG REQUIRED)
  target_link_libraries(amickpic_core PUBLIC avif)
  set(AMICKPIC_WITH_AVIF 1)
endif()

if(AMICKPIC_ENABLE_JXL)
  find_library(JXL_LIBRARY NAMES jxl)
  find_path(JXL_INCLUDE_DIR NAMES jxl/decode.h)
  if(NOT JXL_LIBRARY OR NOT JXL_INCLUDE_DIR)
    message(FATAL_ERROR "AMICKPIC_ENABLE_JXL=ON but libjxl was not found")
  endif()
  target_include_directories(amickpic_core PRIVATE ${JXL_INCLUDE_DIR})
  target_link_libraries(amickpic_core PUBLIC ${JXL_LIBRARY})
  set(AMICKPIC_WITH_JXL 1)
endif()

if(AMICKPIC_ENABLE_RAW)
  find_package(libraw CONFIG REQUIRED)
  target_link_libraries(amickpic_core PUBLIC libraw::raw_r)
  set(AMICKPIC_WITH_RAW 1)
endif()

if(AMICKPIC_ENABLE_EXR)
  find_package(OpenEXR CONFIG REQUIRED)
  target_link_libraries(amickpic_core PUBLIC OpenEXR::OpenEXR)
  set(AMICKPIC_WITH_EXR 1)
endif()

target_compile_definitions(amickpic_core PUBLIC
  AMICKPIC_WITH_HEIF=${AMICKPIC_WITH_HEIF}
  AMICKPIC_WITH_AVIF=${AMICKPIC_WITH_AVIF}
  AMICKPIC_WITH_JXL=${AMICKPIC_WITH_JXL}
  AMICKPIC_WITH_RAW=${AMICKPIC_WITH_RAW}
  AMICKPIC_WITH_EXR=${AMICKPIC_WITH_EXR}
  AMICKPIC_ENABLE_HEIC_ENCODE=$<BOOL:${AMICKPIC_ENABLE_HEIC_ENCODE}>
  AMICKPIC_ALLOW_GPL_DEPS=$<BOOL:${AMICKPIC_ALLOW_GPL_DEPS}>
  AMICKPIC_BUILD_PROFILE="${AMICKPIC_BUILD_PROFILE}"
)
if(MSVC)
  target_compile_definitions(amickpic_core PUBLIC NOMINMAX WIN32_LEAN_AND_MEAN)
endif()

add_library(amickpic_ui STATIC
  src/ui/image_view.cpp
  src/ui/main_window.cpp
  src/ui/batch_dialog.cpp
  src/ui/batch_worker.cpp
)
target_link_libraries(amickpic_ui PUBLIC amickpic_core Qt6::Widgets)

add_executable(amickpic src/app/main.cpp)
target_link_libraries(amickpic PRIVATE amickpic_ui)

add_executable(amickpic-cli src/cli/main.cpp)
target_link_libraries(amickpic-cli PRIVATE amickpic_core Qt6::Gui)

if(BUILD_TESTING)
  add_executable(amickpic_tests tests/tst_core.cpp)
  target_link_libraries(amickpic_tests PRIVATE amickpic_core Qt6::Test Qt6::Gui)
  target_compile_definitions(amickpic_tests PRIVATE
    AMICKPIC_TEST_DATA_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/data")
  add_test(NAME amickpic_tests COMMAND amickpic_tests)

  add_executable(amickpic_ui_tests tests/tst_ui.cpp)
  target_link_libraries(amickpic_ui_tests PRIVATE amickpic_ui Qt6::Test Qt6::Widgets)
  add_test(NAME amickpic_ui_tests COMMAND amickpic_ui_tests)
endif()

message(STATUS "AmickPic profile=${AMICKPIC_BUILD_PROFILE} Qt=${Qt6_VERSION} "
               "HEIF=${AMICKPIC_WITH_HEIF} AVIF=${AMICKPIC_WITH_AVIF} "
               "JXL=${AMICKPIC_WITH_JXL} RAW=${AMICKPIC_WITH_RAW} EXR=${AMICKPIC_WITH_EXR} "
               "GPL=${AMICKPIC_ALLOW_GPL_DEPS}")
