CXX ?= c++
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -Wpedantic -Werror

.PHONY: all test clean
all: log-analyzer
log-analyzer: main.cpp
	$(CXX) $(CXXFLAGS) $< -o $@
test: log-analyzer
	python3 tests/test_cli.py
clean:
	rm -f log-analyzer
