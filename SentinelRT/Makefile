.PHONY: host qnx test clean
host:
	mkdir -p build
	cc -std=c11 -O2 -Wall -Wextra src/main.c -pthread -lm -o build/sentinel-host
qnx:
	mkdir -p build
	qcc -Vgcc_ntox86_64 -std=c11 -O2 -Wall -Wextra src/main.c -pthread -lm -o build/sentinel-qnx
test: host
	python3 tests/test.py
clean:
	rm -rf build

native-host: host
	cc -std=c11 -O2 -Wall -Wextra src/supervisor.c -o build/supervisor-host
native-qnx: qnx
	qcc -Vgcc_ntox86_64 -std=c11 -O2 -Wall -Wextra src/supervisor.c -o build/supervisor-qnx
