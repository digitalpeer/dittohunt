#!/usr/bin/env python
"""
Unit tests for finddups.py
"""
import os
import tempfile
import shutil
import unittest
from dittohunt.finddups import find_duplicates


class TestFindDuplicates(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for testing
        self.test_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        # Clean up the temporary directory
        shutil.rmtree(self.test_dir)
        
    def create_test_files(self, files_data):
        """Helper method to create test files with specific content"""
        file_paths = []
        for filename, content in files_data.items():
            path = os.path.join(self.test_dir, filename)
            with open(path, 'wb') as f:
                f.write(content.encode('utf-8') if isinstance(content, str) else content)
            file_paths.append(path)
        return file_paths
        
    def test_find_duplicates_empty_directory(self):
        """Test finding duplicates in an empty directory"""
        result = find_duplicates(self.test_dir)
        self.assertEqual(result, [])
        
    def test_find_duplicates_single_file(self):
        """Test finding duplicates with only one file"""
        self.create_test_files({'file1.txt': 'content'})
        result = find_duplicates(self.test_dir)
        self.assertEqual(result, [])
        
    def test_find_duplicates_two_identical_files(self):
        """Test finding two identical files"""
        self.create_test_files({
            'file1.txt': 'same content',
            'file2.txt': 'same content'
        })
        result = find_duplicates(self.test_dir)
        # Should find the two identical files
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]), 2)
        # Check that both files are in the result
        file_paths = [os.path.basename(f) for f in result[0]]
        self.assertIn('file1.txt', file_paths)
        self.assertIn('file2.txt', file_paths)
        
    def test_find_duplicates_three_identical_files(self):
        """Test finding three identical files"""
        self.create_test_files({
            'file1.txt': 'same content',
            'file2.txt': 'same content',
            'file3.txt': 'same content'
        })
        result = find_duplicates(self.test_dir)
        # Should find the three identical files
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]), 3)
        
    def test_find_duplicates_mixed_files(self):
        """Test with mixed files - some duplicates, some unique"""
        self.create_test_files({
            'file1.txt': 'same content',
            'file2.txt': 'same content',
            'file3.txt': 'different content',
            'file4.txt': 'unique content'
        })
        result = find_duplicates(self.test_dir)
        # Should find only the two identical files
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]), 2)
        
    def test_find_duplicates_zero_length_files(self):
        """Test that zero-length files are ignored"""
        self.create_test_files({
            'file1.txt': '',
            'file2.txt': '',
            'file3.txt': 'content'
        })
        result = find_duplicates(self.test_dir)
        # Should only find duplicates among non-zero length files
        self.assertEqual(len(result), 0)
        
    def test_find_duplicates_with_symlinks(self):
        """Test that symlinks are properly handled"""
        # Create a regular file
        regular_file = os.path.join(self.test_dir, 'regular.txt')
        with open(regular_file, 'w') as f:
            f.write('content')
            
        # Create a symlink to the regular file
        symlink_file = os.path.join(self.test_dir, 'symlink.txt')
        os.symlink(regular_file, symlink_file)
        
        result = find_duplicates(self.test_dir)
        # Should not include symlinks in results (they're skipped)
        self.assertEqual(len(result), 0)
        
    def test_find_duplicates_with_broken_symlink(self):
        """Test that broken symlinks don't cause issues"""
        # Create a symlink to a non-existent file
        broken_symlink = os.path.join(self.test_dir, 'broken_link.txt')
        os.symlink('/non/existent/file', broken_symlink)
        
        # Create a regular file
        regular_file = os.path.join(self.test_dir, 'regular.txt')
        with open(regular_file, 'w') as f:
            f.write('content')
            
        result = find_duplicates(self.test_dir)
        # Should not crash and should not include broken symlink
        self.assertEqual(len(result), 0)


if __name__ == '__main__':
    unittest.main()
