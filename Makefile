.PHONY: test validate run index status
test: ; python3 -m unittest -v tests.test_all
validate: ; python3 -m hgs validate
run: ; python3 -m hgs run
index: ; python3 -m hgs index
status: ; python3 -m hgs status
