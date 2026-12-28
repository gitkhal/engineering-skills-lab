#include <algorithm>
#include <charconv>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <string_view>
#include <vector>

struct Stats {
    std::uint64_t errors = 0;
    long double total_ms = 0;
    std::vector<int> latencies;
    void add(int status, int latency) {
        errors += status >= 500;
        total_ms += latency;
        latencies.push_back(latency);
    }
    int p95() {
        std::sort(latencies.begin(), latencies.end());
        // ceil(0.95*n) == n - floor(n/20); avoids floating-point rounding.
        return latencies[latencies.size() - latencies.size() / 20 - 1];
    }
};

bool parse_int(std::string_view field, int min, int max, int& value) {
    if (field.empty()) return false;
    auto result = std::from_chars(field.data(), field.data() + field.size(), value);
    return result.ec == std::errc{} &&
           result.ptr == field.data() + field.size() &&
           value >= min && value <= max;
}

bool valid_service(std::string_view name) {
    return !name.empty() && std::all_of(name.begin(), name.end(), [](char c) {
        return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
               (c >= '0' && c <= '9') || c == '_' || c == '-' || c == '.';
    });
}

bool parse_record(std::string_view line, std::string& service, int& status, int& latency) {
    const auto first = line.find('\t');
    if (first == std::string_view::npos) return false;
    const auto second = line.find('\t', first + 1);
    if (second == std::string_view::npos || line.find('\t', second + 1) != std::string_view::npos)
        return false;
    const auto name = line.substr(0, first);
    if (!valid_service(name) ||
        !parse_int(line.substr(first + 1, second - first - 1), 100, 599, status) ||
        !parse_int(line.substr(second + 1), 0, 1000000000, latency))
        return false;
    service = std::string(name);
    return true;
}

void strip_cr(std::string& line) {
    if (!line.empty() && line.back() == '\r') line.pop_back();
}

int main(int argc, char* argv[]) {
    if (argc != 2) {
        std::cerr << "Usage: log-analyzer <requests.tsv>\n";
        return 1;
    }
    std::ifstream input(argv[1]);
    if (!input) {
        std::cerr << "Cannot open input: " << argv[1] << '\n';
        return 1;
    }
    std::string line;
    if (!std::getline(input, line)) {
        std::cerr << "Missing header\n";
        return 1;
    }
    strip_cr(line);
    if (line != "service\tstatus\tlatency_ms") {
        std::cerr << "Expected header: service<TAB>status<TAB>latency_ms\n";
        return 1;
    }

    std::map<std::string, Stats> services;
    std::size_t line_no = 1, rejected = 0;
    while (std::getline(input, line)) {
        ++line_no;
        strip_cr(line);
        std::string service;
        int status = 0, latency = 0;
        if (!parse_record(line, service, status, latency)) {
            std::cerr << "Invalid record at line " << line_no << '\n';
            ++rejected;
            continue;
        }
        services[service].add(status, latency);
    }
    if (input.bad() || !input.eof()) {
        std::cerr << "Input read failed\n";
        return 1;
    }

    std::cout << "service,requests,errors,error_pct,mean_ms,p95_ms\n" << std::fixed
              << std::setprecision(2);
    for (auto& [service, s] : services) {
        const auto n = s.latencies.size();
        std::cout << service << ',' << n << ',' << s.errors << ','
                  << 100.0L * s.errors / n << ',' << s.total_ms / n << ','
                  << s.p95() << '\n';
    }
    return rejected ? 2 : 0;
}
