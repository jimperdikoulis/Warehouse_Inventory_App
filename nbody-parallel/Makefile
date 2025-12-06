CC = gcc
CFLAGS = -O3 -Wall
OMPFLAGS = -fopenmp
LDFLAGS = -lm

SRC_DIR = src
DATA_DIR = data
RESULTS_DIR = results

# Source files
SERIAL_SRC = $(SRC_DIR)/nbody.c
PARALLEL_STATIC_SRC = $(SRC_DIR)/nbody_parallel.c
PARALLEL_DYNAMIC_SRC = $(SRC_DIR)/nbody_dynamic.c
PARALLEL_GUIDED_SRC = $(SRC_DIR)/nbody_guided.c

# Executables
SERIAL_BIN = nbody_serial
PARALLEL_STATIC_BIN = nbody_static
PARALLEL_DYNAMIC_BIN = nbody_dynamic
PARALLEL_GUIDED_BIN = nbody_guided

.PHONY: all clean serial parallel test

all: serial parallel

serial: $(SERIAL_BIN)

parallel: $(PARALLEL_STATIC_BIN) $(PARALLEL_DYNAMIC_BIN) $(PARALLEL_GUIDED_BIN)

$(SERIAL_BIN): $(SERIAL_SRC)
	$(CC) $(CFLAGS) $< -o $@ $(LDFLAGS)

$(PARALLEL_STATIC_BIN): $(PARALLEL_STATIC_SRC)
	$(CC) $(CFLAGS) $(OMPFLAGS) $< -o $@ $(LDFLAGS)

$(PARALLEL_DYNAMIC_BIN): $(PARALLEL_DYNAMIC_SRC)
	$(CC) $(CFLAGS) $(OMPFLAGS) $< -o $@ $(LDFLAGS)

$(PARALLEL_GUIDED_BIN): $(PARALLEL_GUIDED_SRC)
	$(CC) $(CFLAGS) $(OMPFLAGS) $< -o $@ $(LDFLAGS)

clean:
	rm -f $(SERIAL_BIN) $(PARALLEL_STATIC_BIN) $(PARALLEL_DYNAMIC_BIN) $(PARALLEL_GUIDED_BIN)
	rm -f results
	rm -rf $(RESULTS_DIR)/*

test: all
	@echo "Running serial version..."
	./$(SERIAL_BIN) $(DATA_DIR)/exp2_20k.sim
	@echo ""
	@echo "Running parallel static version..."
	./$(PARALLEL_STATIC_BIN) $(DATA_DIR)/exp2_20k.sim
