BLOOD ?= blood
BIN = openshopblood

.PHONY: all check test lint build test-ui bench clean

all: build

check:
	$(BLOOD) check

test:
	$(BLOOD) test

lint:
	$(BLOOD) lint

build:
	$(BLOOD) build -o $(BIN)

test-ui: build
	mkdir -p test-artifacts
	SDL_VIDEODRIVER=dummy ./$(BIN) --self-test-ui

bench: build
	./$(BIN) --bench $(or $(ITERS),3)
	rm -rf tmp

clean:
	rm -f $(BIN) openshopblood_bench
	rm -rf tmp test-artifacts
