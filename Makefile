PYTHON=python3
DESTDIR=/
PROJECT=dittohunt
RCC ?= pyrcc5

GENERATED = dittohunt/dittohunt_rc.py

all: $(GENERATED)

dittohunt/%_rc.py: dittohunt/res/%.qrc
	$(RCC) $< -o $@
# Get rid of the generated PyQt import and use our own wrapper
	sed -i 's/from PyQt[45] import .*/from .qt import */' $@

LINT_FILES=dittohunt/dittohunt.py

pylint:
	pylint --reports=n $(LINT_FILES)

source: $(GENERATED)
	$(PYTHON) setup.py sdist $(COMPILE)

wheel: $(GENERATED)
	$(PYTHON) setup.py bdist_wheel $(COMPILE)

install:
	$(PYTHON) setup.py install --root $(DESTDIR) --prefix=/usr $(COMPILE)

builddeb: $(GENERATED)
	$(PYTHON) setup.py sdist $(COMPILE) --dist-dir=../
	rename -f 's/$(PROJECT)-(.*)\\.tar\\.gz/$(PROJECT)_$$1\\.orig\\.tar\\.gz/' ../*
	dpkg-buildpackage -uc -us -b

clean:
	$(PYTHON) setup.py clean
	$(MAKE) -f $(CURDIR)/debian/rules clean
	rm -f *.pyc dittohunt/*.pyc *.pyo dittohunt/*.pyo $(GENERATED)
	rm -rf dist build dittohunt.egg-info dittohunt/__pycache__
