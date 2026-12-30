cmake_minimum_required(VERSION 3.20)
project(my_project LANGUAGES C)

set(CMAKE_C_STANDARD 23)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

add_executable({name}
    src/main.c
)

target_include_directories({name} PRIVATE include)

if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options({name} PRIVATE
        -Wall
        -Wextra
        -Wpedantic
    )
endif()