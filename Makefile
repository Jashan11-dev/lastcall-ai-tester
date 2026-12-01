# Convenience targets. BACKEND=junit (default, real JUnit) or BACKEND=shim (dev only).
BACKEND ?= junit
RUN ?= run1

setup:
	./setup.sh

validate:
	python3 harness/validate_benchmark.py --backend $(BACKEND)

selftest:
	python3 harness/selftest.py --backend $(BACKEND)

prompts:
	python3 harness/build_prompts.py

collect:
	python3 harness/collect.py --run $(RUN) --model "$(MODEL)" --collector "$(WHO)"

evaluate:
	python3 harness/run_eval.py --backend $(BACKEND)

analyze:
	python3 harness/analyze.py

all: validate evaluate analyze

.PHONY: setup validate selftest prompts collect evaluate analyze all
