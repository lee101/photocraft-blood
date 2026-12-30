BLOOD ?= blood
BIN = openshopblood
ifeq ($(shell uname -s),Darwin)
export LIBRARY_PATH := $(shell brew --prefix)/lib$(if $(LIBRARY_PATH),:$(LIBRARY_PATH))
endif

.PHONY: all check test lint build release test-ui visualbench bench clean

all: build

check:
	$(BLOOD) check

test:
	$(BLOOD) test

lint:
	$(BLOOD) lint

build:
	$(BLOOD) build -o $(BIN)

release:
	$(BLOOD) build --release --opt 3 --lto thin -o $(BIN)

test-ui: build
	mkdir -p test-artifacts
	SDL_VIDEODRIVER=dummy ./$(BIN) --self-test-ui

visualbench: test-ui
	uv run port/visualbench_compare.py --convert-bmps test-artifacts --init-ref

bench: build
	./$(BIN) --bench $(or $(ITERS),3)
	rm -rf tmp

clean:
	rm -f $(BIN) openshopblood_bench
	rm -rf tmp test-artifacts
