.PHONY: test lint

# Run every shell test with macOS's built-in bash 3.2, the bash the lessons use.
test:
	@status=0; for t in test/sh/test_*.sh; do /bin/bash "$$t" || status=1; done; exit $$status

lint:
	shellcheck -s bash -x lib/*.sh $(wildcard day*/teach.sh) test/sh/*.sh
