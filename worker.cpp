#include <charconv>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
#include <string_view>

#include <httplib.h>
#include <nlohmann/json.hpp>

namespace {

using nlohmann::json;

constexpr std::string_view job_id = "sample-lines";

int report_error(std::string_view message) {
    std::cerr << message << '\n';
    return 1;
}

int run_demo(int port, const std::filesystem::path& fixture) {
    httplib::Client server("127.0.0.1", port);
    server.set_connection_timeout(2);
    server.set_read_timeout(2);
    server.set_write_timeout(2);

    const auto job_response = server.Get("/job");
    if (!job_response || job_response->status != 200) {
        return report_error("The local job server is unavailable");
    }
    const auto job = json::parse(job_response->body, nullptr, false);
    if (job != json{{"id", job_id}, {"operation", "count_lines"}}) {
        return report_error("Unsupported demo job");
    }

    std::ifstream input(fixture);
    if (!input) {
        return report_error("Cannot open the local text fixture");
    }
    std::size_t count = 0;
    for (std::string line; std::getline(input, line);) {
        ++count;
    }
    if (input.bad()) {
        return report_error("Cannot read the local text fixture");
    }

    json result = {{"id", job_id}, {"line_count", count}};
    const auto answer = server.Post("/result", result.dump(), "application/json");
    if (!answer || answer->status != 200) {
        return report_error("The local server did not accept the result");
    }
    const auto response = json::parse(answer->body, nullptr, false);
    if (response != json{{"status", "accepted"}} &&
        response != json{{"status", "already_recorded"}}) {
        return report_error("The local server returned an invalid answer");
    }
    result["status"] = response.at("status");
    std::cout << result.dump() << '\n';
    return 0;
}

} // namespace

int main(int argc, char* argv[]) {
    if (argc != 3) {
        return report_error("Usage: web_agent_demo PORT LOCAL_TEXT_FIXTURE");
    }
    const std::string_view port_arg(argv[1]);
    int port = 0;
    const auto parsed = std::from_chars(port_arg.data(), port_arg.data() + port_arg.size(), port);
    if (parsed.ec != std::errc{} || parsed.ptr != port_arg.data() + port_arg.size() || port < 1 || port > 65535) {
        return report_error("Expected a loopback port between 1 and 65535");
    }
    return run_demo(port, argv[2]);
}
