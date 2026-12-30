#!/usr/bin/python
#
# Ditto Hunt
#
# Copyright (c) 2017 Joshua Henderson <digitalpeer@digitalpeer.com>
#
# SPDX-License-Identifier: GPL-3.0

"""Ditto Hunt - A duplicate file finder, previewer, and deleter."""
import sys
import os
import subprocess
import codecs
from collections import defaultdict
import shutil
from .qt import *
from .version import __version__
from .finddups import find_duplicates
from .dittohunt_rc import *
from datetime import datetime
import humanize
from . import guisave

def checked_files(tree):
    """ Returns a list of checked file names. """
    checked = list()
    iterator = QTreeWidgetItemIterator(tree)
    while iterator.value():
        item = iterator.value()
        if item.checkState(1) == Qt.Checked:
            checked.append(item.text(0))
        iterator += 1
    return checked

def delete_move_file(files, movedir=None):
    """ Delete or move the specified files. """
    for f in files:
        QApplication.processEvents()
        if movedir is None:
            os.remove(f)
        else:
            # special handling of drive, and also the fact that os.path.join
            # won't join an absolute path
            drive, path = os.path.splitdrive(os.path.abspath(f))
            target = os.path.join(movedir, path.lstrip(os.sep))
            if not os.path.exists(os.path.dirname(target)):
                os.makedirs(os.path.dirname(target))
            shutil.move(f, target)

def file_size(path):
    """Get file size in human readable format."""
    info = QFileInfo(path)
    return humanize.naturalsize(info.size())

def modified_time(path):
    """Get modified time in human readable format."""
    past_date = datetime.now() - datetime.fromtimestamp(os.path.getmtime(path))
    return humanize.precisedelta(past_date)

class FindThread(QThread):
    """ Thread to handle file searching so we don't block the main thread. """
    done = QtCore.pyqtSignal(list, str, name='done')

    def __init__(self, parent, path):
        super(FindThread, self).__init__(parent)
        self.path = path

    def run(self):
        errorstr = None
        dups = []
        try:
            dups = find_duplicates(self.path)
        except Exception as e:
            errorstr = str(e)
        self.done.emit(dups, errorstr)

class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super(MainWindow, self).__init__(parent)
        load_ui_widget(os.path.join(os.path.dirname(__file__), 'dittohunt.ui'),
                       self)

        self.path = None
        self.progress_dialog = None
        self.thread = None

        self.splitter.setStretchFactor(0, 10)
        self.splitter.setStretchFactor(1, 90)

        self.tree.headerItem().setText(0, "Path")
        self.tree.headerItem().setText(1, "Selected")
        self.tree.headerItem().setText(2, "Size")
        self.tree.headerItem().setText(3, "Modified")
        self.tree.header().setSectionResizeMode(QHeaderView.Stretch)
        self.tree.setAnimated(True)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.onOpenMenu)
        self.tree.itemSelectionChanged.connect(self.onItemSelected)

        self.imageLabel.setBackgroundRole(QPalette.Base)
        self.imageLabel.setSizePolicy(QSizePolicy.Ignored,
                                      QSizePolicy.Ignored)
        self.imageLabel.installEventFilter(self)
        self.imageLabel.setText("PREVIEW")
        self.imageLabel.setStyleSheet('color: lightgrey')

        self.actionOpen.triggered.connect(self.onOpen)
        self.actionQuit.triggered.connect(self.close)
        self.actionSelectAll.triggered.connect(self.onSelectAll)
        self.actionSelectNone.triggered.connect(self.onSelectNone)
        self.actionExpandAll.triggered.connect(self.onExpandAll)
        self.actionCollapseAll.triggered.connect(self.onCollapseAll)
        self.actionAbout.triggered.connect(self.onAbout)
        self.actionAboutQt.triggered.connect(QApplication.aboutQt)
        self.deleteButton.clicked.connect(self.onBtnDelete)
        self.deleteButton.setEnabled(False)
        self.moveButton.clicked.connect(self.onBtnMove)
        self.moveButton.setEnabled(False)
        self.refreshButton.clicked.connect(self.onBtnRefresh)
        self.refreshButton.setEnabled(False)

        parent_group_sort = QActionGroup(self)
        parent_group_sort.addAction(self.actionSortParentByName)
        parent_group_sort.addAction(self.actionSortParentByTime)
        parent_group_sort.addAction(self.actionSortParentBySize)
        self.actionSortParentByName.toggled.connect(self.onOptionChanged)
        self.actionSortParentByTime.toggled.connect(self.onOptionChanged)
        self.actionSortParentBySize.toggled.connect(self.onOptionChanged)

        child_group_sort = QActionGroup(self)
        child_group_sort.addAction(self.actionSortChildByName)
        child_group_sort.addAction(self.actionSortChildByTime)
        self.actionSortChildByName.toggled.connect(self.onOptionChanged)
        self.actionSortChildByTime.toggled.connect(self.onOptionChanged)

        self.status = QLabel()
        self.statusBar().addPermanentWidget(self.status)

        self.settings = QtCore.QSettings('dittohunt', 'dittohunt')
        self.settings.beginGroup("mainWindow")
        guisave.load(self, self.settings)
        self.settings.endGroup()

    def onOpenMenu(self, position):
        indexes = self.tree.selectedIndexes()
        if len(indexes) > 0:
            level = 0
            index = indexes[0]
            while index.parent().isValid():
                index = index.parent()
                level += 1

        if level == 0 or level == 1:
            menu = QMenu()
            menu.addAction(QAction("Open File", self,
                                   triggered=self.onOpenFile))
            menu.addAction(QAction("Copy Path To Clipboard", self,
                                   triggered=self.onCopyToClipboard))
            menu.exec_(self.tree.viewport().mapToGlobal(position))

    def eventFilter(self, widget, event):
        if event.type() == QEvent.Resize and widget is self.imageLabel:
            self.onItemSelected()
            return True
        return QMainWindow.eventFilter(self, widget, event)

    def onCopyToClipboard(self):
        selected = self.tree.selectedItems()
        if selected:
            path = selected[0].text(0)
            clipboard = QApplication.clipboard()
            clipboard.setText(os.path.abspath(path))

    def resetView(self):
        self.imageLabel.clear()
        self.imageLabel.setText("PREVIEW")
        self.tree.clear()
        self.status.setText("")

    def hunt(self):
        self.resetView()

        self.progress_dialog = QProgressDialog(self)
        self.progress_dialog.setWindowModality(Qt.WindowModal)
        self.progress_dialog.setWindowTitle("Searching")
        self.progress_dialog.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint)
        self.progress_dialog.setLabelText("Finding duplicate files...")
        self.progress_dialog.setMinimum(0)
        self.progress_dialog.setMaximum(0)
        self.progress_dialog.setValue(-1)
        self.progress_dialog.setCancelButton(None)
        self.progress_dialog.setAttribute(Qt.WA_DeleteOnClose)
        self.progress_dialog.show()

        self.thread = FindThread(self, self.path)
        self.thread.done.connect(self.onDone)
        self.thread.start()

    def onOpen(self):
        dialog = QFileDialog(self)
        dialog.setWindowTitle("Open Directory")
        dialog.setFileMode(QFileDialog.Directory)
        if dialog.exec_() == QDialog.Accepted:
            self.path = dialog.selectedFiles()[0]
            self.hunt()

    def onSelectAll(self):
        iterator = QTreeWidgetItemIterator(self.tree)
        while iterator.value():
            item = iterator.value()
            item.setCheckState(1, Qt.Checked)
            iterator += 1

    def onSelectNone(self):
        iterator = QTreeWidgetItemIterator(self.tree)
        while iterator.value():
            item = iterator.value()
            item.setCheckState(1, Qt.Unchecked)
            iterator += 1

    def onExpandAll(self):
        iterator = QTreeWidgetItemIterator(self.tree,
                                           QTreeWidgetItemIterator.HasChildren)
        while iterator.value():
            item = iterator.value()
            item.setExpanded(True)
            iterator += 1

    def onCollapseAll(self):
        iterator = QTreeWidgetItemIterator(self.tree,
                                           QTreeWidgetItemIterator.HasChildren)
        while iterator.value():
            item = iterator.value()
            item.setExpanded(False)
            iterator += 1

    def onDone(self, dups, errorstr):
        if errorstr:
            msg = "An unhandled exception occurred trying to search files."
            errorbox = QMessageBox(self)
            errorbox.setText(msg + "\n\n" + errorstr)
            errorbox.setWindowTitle("Error")
            errorbox.exec_()
            self.path = None
        else:
            if self.actionSortParentByName.isChecked():
                dups = sorted(dups,
                              key=lambda name: name[0],
                              reverse=self.actionSortParentDescending.isChecked())
            elif self.actionSortParentByTime.isChecked():
                dups = sorted(dups,
                              key=lambda name: os.path.getmtime(name[0]),
                              reverse=self.actionSortParentDescending.isChecked())
            elif self.actionSortParentBySize.isChecked():
                dups = sorted(dups,
                              key=lambda name: os.path.getsize(name[0]),
                              reverse=self.actionSortParentDescending.isChecked())

            for dup in dups:
                self.addDuplicates(dup)

            self.status.setText("Found {} files with at least one"
                                " duplicate.".format(len(dups)))
            if (len(dups)) == 0:
                msg = "No duplicate files found."
                msgbox = QMessageBox(self)
                msgbox.setText(msg)
                msgbox.setWindowTitle("Notice")
                msgbox.setWindowFlags(msgbox.windowFlags() & ~Qt.WindowMinimizeButtonHint & ~Qt.WindowMaximizeButtonHint)
                msgbox.exec_()
            self.refreshButton.setEnabled(True)
            self.deleteButton.setEnabled(True)
            self.moveButton.setEnabled(True)

        self.progress_dialog.close()

    def onBtnDelete(self):
        checked = checked_files(self.tree)
        notice = ("Are you sure you want to permanently delete {} selected"
                  " files?").format(len(checked))
        reply = QMessageBox.question(self, 'Delete Files',
                                     notice,
                                     QMessageBox.Yes,
                                     QMessageBox.No)
        if reply == QMessageBox.Yes:
            delete_move_file(checked)
            self.hunt()

    def onBtnMove(self):
        dialog = QFileDialog(self)
        dialog.setWindowTitle("Destination Directory")
        dialog.setFileMode(QFileDialog.Directory)
        if dialog.exec_() == QDialog.Accepted:
            path = dialog.selectedFiles()[0]

            checked = checked_files(self.tree)
            notice = ("Are you sure you want to move {} selected files?"
                      " Existing files will be overwritten.").format(len(checked))
            reply = QMessageBox.question(self, 'Move Files',
                                     notice,
                                     QMessageBox.Yes,
                                     QMessageBox.No)
            if reply == QMessageBox.Yes:
                delete_move_file(checked, path)
                self.hunt()

    def onBtnRefresh(self):
        if self.path:
            self.hunt()

    def onOptionChanged(self, checked):
        self.resetView()

    def onOpenFile(self):
        selected = self.tree.selectedItems()
        if selected:
            path = selected[0].text(0)
            # Cross-platform file opening
            try:
                import platform
                if platform.system() == "Windows":
                    os.startfile(path)
                elif platform.system() == "Darwin":  # macOS
                    subprocess.call(['open', path])
                else:  # Linux and others
                    subprocess.call(['xdg-open', path])
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Could not open file: {str(e)}")

    def onItemSelected(self):
        selected = self.tree.selectedItems()
        if selected:
            image = QImage(selected[0].text(0))
            if image.isNull():
                self.imageLabel.clear()
                self.imageLabel.setText("PREVIEW")
                return
            pixmap = QPixmap.fromImage(image)
            width = min(pixmap.width(), self.imageLabel.width())
            height = min(pixmap.height(), self.imageLabel.height())
            self.imageLabel.setPixmap(pixmap.scaled(width, height,
                                                    Qt.KeepAspectRatio))

    def onAbout(self):
        """About menu clicked."""
        msg = QMessageBox(self)
        image = QImage(":/icons/32x32/dittohunt.png")
        pixmap = QPixmap(image).scaledToHeight(32,
                                               Qt.SmoothTransformation)
        msg.setIconPixmap(pixmap)
        msg.setInformativeText("Copyright (c) 2017 Joshua Henderson")
        msg.setWindowTitle("Ditto Hunt " + __version__)
        with codecs.open(os.path.join(os.path.dirname(__file__),'LICENSE.txt'),
                         encoding='utf-8') as f:
            msg.setDetailedText(f.read())
        msg.setText(
            "<p><b>Ditto Hunt</b> is a duplicate file finder that quickly finds"
            " duplicate files recursively under a folder and allows you to"
            " preview and then select which versions should be deleted or moved"
            " to another folder.  It does not use filenames for comparison,"
            " and instead does a binary comparison of all files.</p>"
            "<p>This utility is handy, for example, if you have a bunch of"
            " images and want to find and get rid of duplicate images.</p>")

        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()

    def addDuplicates(self, duplist):
        """ Add the list of duplicate files to the tree. """
        if self.actionSortChildByTime.isChecked():
            duplist = sorted(duplist,
                             key=lambda name: os.path.getmtime(name),
                             reverse=self.actionSortChildDescending.isChecked())
        else:
            duplist = sorted(duplist,
                             reverse=self.actionSortChildDescending.isChecked())

        # pick the first one to be the parent
        parent = QTreeWidgetItem(self.tree)
        parent.setText(0, duplist[0])
        parent.setCheckState(1, Qt.Unchecked)
        parent.setText(2, file_size(duplist[0]))
        parent.setText(3, modified_time(duplist[0]))
        parent.setExpanded(True)

        # all the rest are children
        for dup in duplist[1:]:
            child = QTreeWidgetItem(parent)
            child.setText(0, dup)
            if self.actionAutoSelect.isChecked():
                child.setCheckState(1, Qt.Checked)
            else:
                child.setCheckState(1, Qt.Unchecked)
            child.setText(2, file_size(dup))
            # Fixed: Set the parent's modified time from the first item
            parent.setText(3, modified_time(duplist[0]))

    def closeEvent(self, unused_event):
        """Handle window close event."""
        _ = unused_event
        self.settings.beginGroup("mainWindow")
        guisave.save(self, self.settings, [
            "actionAutoSelect",
            "actionSortParentDescending",
            "actionSortChildDescending",
            "actionSortParentByName",
            "actionSortParentByTime",
            "actionSortParentBySize",
            "actionSortChildByTime",
            "actionSortChildByName"
        ])
        self.settings.endGroup()

def main():
    """Create main app and window."""
    app = QApplication(sys.argv)
    app.setApplicationName("Ditto Hunt")
    win = MainWindow(None)
    win.setWindowTitle("Ditto Hunt")
    win.show()

    if len(sys.argv) >= 2:
        win.path = sys.argv[1]
        win.hunt()

    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
