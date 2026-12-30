Ditto Hunt
==========

Ditto Hunt is a duplicate file finder that quickly finds duplicate files
recursively under a folder and allows you to preview and then select which
versions should be deleted or moved to another folder.  It does not use
filenames for comparison, and instead does a binary comparison of all files.

This utility is handy, for example, if you have a bunch of images and want to
find and get rid of duplicate images.  However, it can be used with any file
type.


Features
--------

* Quick duplicate file search.
* Multi platform.
* Easy and straightforward to use.


Behavior notes
-------------

* Zero-length files are skipped.
* Symlinked directories are followed; symlinked files are not reported as
  duplicates of their targets.
* Files that cannot be read are skipped with an error on stderr.


Runtime Requirements
--------------------

* Python 3.8 or later
* PyQt5 (installed automatically via the ``qt`` extra, or provided by
  your system package manager)


Installation
------------

On Ubuntu or Debian, first install dependencies using the system package
manager:

    sudo apt-get install python3-pyqt5 python3-pip

Then, use pip to install dittohunt:

    pip install [--user] 'dittohunt[qt]'

Or, if you're installing from source:

    pip install [--user] './dittohunt-<version>.tar.gz[qt]'

The --user option causes dittohunt to be installed in your home directory under
~/.local. You may have to add this to your path in some environments.

Then, if you somehow get fed up with Ditto Hunt's awesomeness, uninstall it.

    pip uninstall dittohunt


Running
-------

Just execute `dittohunt`.


Screenshots
-----------
![Main Window](https://raw.githubusercontent.com/digitalpeer/dittohunt/master/screenshots/main_window.png)


License
-------

Ditto Hunt is licensed under GPL Version 3.  See the `LICENSE.txt` file.  `qt.py`
is licensed under 3-clause BSD.  `pyside_dynamic.py` is MIT licensed.
