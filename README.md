# Web Agent Local Demo

A local C++17 portfolio demo of a job lifecycle. A Python test server serves a fixed job on `127.0.0.1`. The C++ worker counts lines in a sample file supplied locally and posts a JSON result. The server records the first result and acknowledges an identical repeat.

![Terminal demonstration](docs/demo.gif)

## Run

Install CMake 3.20+, a C++17 compiler, Git, and Python 3.9+. CMake fetches the two C++ dependencies on the first configure.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure --no-tests=error
python3 demo.py --worker build/web_agent_demo
```

For a Visual Studio build on Windows, use `python demo.py --worker build/Release/web_agent_demo.exe`.

```text
Local server ready on 127.0.0.1
Job sample-lines: count lines in fixtures/sample.txt
First delivery: {"id":"sample-lines","line_count":3,"status":"accepted"}
Repeat delivery: {"id":"sample-lines","line_count":3,"status":"already_recorded"}
```

## What the tests cover

- The worker returns the fixture's line count and the server records the result once.
- An unknown operation returns an error before a result is submitted.
- A local server that cannot be reached produces an actionable error.

The worker accepts the fixed `sample-lines` job and reads the fixture path supplied by the local launcher. Windows and Ubuntu builds run the same HTTP checks in CI.

## Team project

The original Web Agent was a university team project. Ivan Nemtsov led planning, coordinated responsibilities across the team, and communicated with the project stakeholder. This repository demonstrates the job lifecycle with a small, independent C++ worker and local fixtures. [Original team repository](https://github.com/Senseiasf/Lab1_CrossPlatrofrm_Web_Agent)
