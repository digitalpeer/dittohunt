#!/usr/bin/python
#
# Ditto Hunt
#
# Copyright (c) 2017 Joshua Henderson <digitalpeer@digitalpeer.com>
#
# SPDX-License-Identifier: GPL-3.0
import os
import sys
import errno
from hashlib import sha1
from pprint import pprint
from collections import defaultdict

def _sha1(file_path, block_size=1024 * 1024):
    """Calculate SHA1 hash of a file."""
    s = sha1()
    try:
        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(block_size)
                if not chunk:
                    break
                s.update(chunk)
        return s.hexdigest()
    except (OSError, IOError) as e:
        # Log the error but continue processing
        print(f"Error reading file {file_path}: {e}", file=sys.stderr)
        return None

def _get_file_sizes(path):
    """Get all files in directory tree grouped by size."""
    sizes = defaultdict(list)
    for root, dirs, filenames in os.walk(str(path), followlinks=True):
        for filename in filenames:
            file_path = os.path.join(root, filename)
            if os.path.islink(file_path):
                continue
            try:
                # This can result in FileNotFoundError, for example, when there
                # is a bad symlink.  Just ignore this specific error.
                size = os.path.getsize(file_path)
                if size > 0:  # Skip zero-length files
                    sizes[size].append(file_path)
            except OSError as e:
                if e.errno == errno.ENOENT:
                    pass
                else:
                    raise
    return sizes

def _filter_by_size(sizes):
    """Filter to only include groups with multiple files (duplicates)."""
    return [x for x in sizes.values() if len(x) > 1]

def _calculate_hashes(paths, status_callback=None):
    """Calculate hashes for a list of file paths."""
    files = defaultdict(list)
    for file_path in paths:
        if status_callback is not None:
            status_callback(file_path)
        key = _sha1(file_path)
        if key is not None:
            files[key].append(file_path)
    return files

def find_duplicates(path, status_callback=None):
    """
    Find duplicate files in a directory tree.
    
    Args:
        path (str): Directory to search for duplicates
        status_callback (callable): Optional callback for progress updates
        
    Returns:
        list: List of lists, where each inner list contains paths to duplicate files
    """
    # Validate that path exists
    if not os.path.exists(path):
        raise OSError(f"Path does not exist: {path}")
    
    if not os.path.isdir(path):
        raise OSError(f"Path is not a directory: {path}")

    # First find files by equal size
    sizes = _get_file_sizes(path)
    
    # Filter to only include groups with multiple files (duplicates)
    size_duplicates = _filter_by_size(sizes)
    
    # Now compare hashes of equal size files
    all_paths = [path for paths in size_duplicates for path in paths]
    files = _calculate_hashes(all_paths, status_callback)
    
    # Filter to only include groups with multiple files (duplicates)
    duplicates = [x for x in files.values() if len(x) > 1]
    return duplicates

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("usage: finddups.py PATH")
        sys.exit()

    path = sys.argv[1]
    files = find_duplicates(path)

    for dups in files:
        print("\n\n---")
        pprint(dups)
        print("---")

    print("\n%s files have duplicates\n" % len(files))
