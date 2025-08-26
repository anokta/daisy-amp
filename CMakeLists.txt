cmake_minimum_required(VERSION 3.20)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

include(FetchContent)
FetchContent_Declare(
  libdaisy
  GIT_REPOSITORY https://github.com/electro-smith/libDaisy.git
  GIT_TAG 8d106a2c822f687bcb8c86bed0b6f2c22f680999
)
FetchContent_MakeAvailable(libdaisy)
target_compile_definitions(
  daisy PUBLIC
  BOOT_APP # Use the Daisy bootloader.
)
target_compile_options(
  daisy PUBLIC
  -w
)
include_directories(${libdaisy_SOURCE_DIR}/src)

project(daisy-amp)

if(MSVC)
  add_compile_options(
    /W4
    /WX
  )
elseif(APPLE)
  add_compile_options(
    -Wall
    -Wextra
    -Wno-missing-field-initializers
    -Wno-unused-lambda-capture
    -Werror
  )
else()
  add_compile_options(
    -Wall
    -Wextra
    -Wno-missing-field-initializers
    -Werror
  )
endif()

set(DAISY_TARGET amp)
set(DAISY_LINKER_SCRIPT ${libdaisy_SOURCE_DIR}/core/STM32H750IB_sram.lds)

add_executable(
  ${DAISY_TARGET}
  main.cpp
)
set_target_properties(
  ${DAISY_TARGET} PROPERTIES
  SUFFIX ".elf"
  LINK_DEPENDS ${DAISY_LINKER_SCRIPT}
)
target_compile_options(
  ${DAISY_TARGET} PUBLIC
  -Os
  -Wall
  -Wno-attributes
  -Wno-strict-aliasing
  -Wno-maybe-uninitialized
  -Wno-missing-attributes
  -Wno-stringop-overflow
  -Wno-error=reorder
  -Wno-error=sign-compare
  -fexceptions
  -DQ_DONT_USE_THREADS=1
  $<$<COMPILE_LANGUAGE:CXX>:-Wno-register>
)
target_link_libraries(
  ${DAISY_TARGET} PUBLIC
  daisy
)
target_link_options(
  ${DAISY_TARGET} PUBLIC
  -T ${DAISY_LINKER_SCRIPT}
  -Wl,-Map=${DAISY_TARGET}.map,--cref
  -Wl,--check-sections
  -Wl,--unresolved-symbols=report-all
  -Wl,--warn-common
  -Wl,--warn-section-align
  -Wl,--print-memory-usage
)

add_custom_command(
  TARGET ${DAISY_TARGET} POST_BUILD
  COMMAND ${CMAKE_OBJCOPY}
  ARGS -O ihex
  -S ${DAISY_TARGET}.elf
  ${DAISY_TARGET}.hex
  BYPRODUCTS
  ${DAISY_TARGET}.hex
  COMMENT "Generating HEX image"
  VERBATIM
)
add_custom_command(
  TARGET ${DAISY_TARGET} POST_BUILD
  COMMAND ${CMAKE_OBJCOPY}
  ARGS -O binary
  -S ${DAISY_TARGET}.elf
  ${DAISY_TARGET}.bin
  BYPRODUCTS
  ${DAISY_TARGET}.bin
  COMMENT "Generating binary image"
  VERBATIM
)

add_custom_target(
  ${DAISY_TARGET}_program_dfu
  COMMAND dfu-util -a 0 -s 0x90040000:leave -D ${DAISY_TARGET}.bin -d ,0483:df11
)
