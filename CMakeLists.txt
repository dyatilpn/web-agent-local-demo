cmake_minimum_required(VERSION 3.20)
project(web_agent_local_demo LANGUAGES CXX)

include(FetchContent)
FetchContent_Declare(httplib
    GIT_REPOSITORY https://github.com/yhirose/cpp-httplib.git
    GIT_TAG v0.15.3
    GIT_SHALLOW TRUE)
FetchContent_Declare(json
    GIT_REPOSITORY https://github.com/nlohmann/json.git
    GIT_TAG v3.11.3
    GIT_SHALLOW TRUE)
FetchContent_MakeAvailable(httplib json)

add_executable(web_agent_demo worker.cpp)
target_compile_features(web_agent_demo PRIVATE cxx_std_17)
target_link_libraries(web_agent_demo PRIVATE httplib::httplib nlohmann_json::nlohmann_json)
if(WIN32)
    target_link_libraries(web_agent_demo PRIVATE ws2_32)
endif()

include(CTest)
if(BUILD_TESTING)
    find_package(Python3 3.9 REQUIRED COMPONENTS Interpreter)
    add_test(NAME local_job_protocol
        COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/test_demo.py" "$<TARGET_FILE:web_agent_demo>")
    set_tests_properties(local_job_protocol PROPERTIES TIMEOUT 30)
endif()
