// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "main_window.h"

#include "../core/conversion.h"
#include "../core/format_catalog.h"
#include "../core/image_io.h"
#include "batch_dialog.h"
#include "image_view.h"

#include <QAction>
#include <QFileDialog>
#include <QFileInfo>
#include <QKeySequence>
#include <QLabel>
#include <QMenu>
#include <QMenuBar>
#include <QMessageBox>
#include <QStatusBar>
#include <QToolBar>
#include <QtMath>

namespace amickpic {

namespace {

QString formatFilter(bool write) {
    const QVector<FormatInfo> catalog = formatCatalog();
    QStringList exts = filterNames(catalog, !write);
    if (write) {
        exts.clear();
        for (const FormatInfo& f : catalog) {
            if (f.canWrite) exts << f.extensions;
        }
        exts.removeDuplicates();
    }
    QStringList globs;
    for (const QString& ext : exts) globs << QStringLiteral("*.") + ext;
    QString label = write ? QStringLiteral("Images") : QStringLiteral("Images");
    return label + QStringLiteral(" (") + globs.join(QLatin1Char(' ')) + QStringLiteral(");;All files (*)");
}

} // namespace

MainWindow::MainWindow(QWidget* parent) : QMainWindow(parent) {
    setWindowTitle(QStringLiteral("Amick Pic"));
    resize(1100, 760);

    m_view = new ImageView(this);
    setCentralWidget(m_view);
    m_status = new QLabel(this);
    statusBar()->addPermanentWidget(m_status);

    QMenu* fileMenu = menuBar()->addMenu(QStringLiteral("&File"));
    QAction* openAction = fileMenu->addAction(QStringLiteral("&Open..."));
    openAction->setShortcut(QKeySequence::Open);
    QAction* convertAction = fileMenu->addAction(QStringLiteral("&Convert As..."));
    convertAction->setShortcut(QKeySequence(QStringLiteral("Ctrl+Shift+S")));
    QAction* batchAction = fileMenu->addAction(QStringLiteral("&Batch Convert..."));
    batchAction->setShortcut(QKeySequence(QStringLiteral("Ctrl+B")));
    fileMenu->addSeparator();
    QAction* quitAction = fileMenu->addAction(QStringLiteral("&Quit"));
    quitAction->setShortcut(QKeySequence::Quit);

    QMenu* viewMenu = menuBar()->addMenu(QStringLiteral("&View"));
    QAction* fitAction = viewMenu->addAction(QStringLiteral("&Fit"));
    fitAction->setShortcut(QKeySequence(QStringLiteral("Ctrl+0")));
    QAction* zoomInAction = viewMenu->addAction(QStringLiteral("Zoom &In"));
    zoomInAction->setShortcut(QKeySequence::ZoomIn);
    QAction* zoomOutAction = viewMenu->addAction(QStringLiteral("Zoom &Out"));
    zoomOutAction->setShortcut(QKeySequence::ZoomOut);

    QMenu* helpMenu = menuBar()->addMenu(QStringLiteral("&Help"));
    QAction* aboutAction = helpMenu->addAction(QStringLiteral("&About Amick Pic"));

    QToolBar* toolbar = addToolBar(QStringLiteral("Main"));
    toolbar->addAction(openAction);
    toolbar->addAction(convertAction);
    toolbar->addAction(batchAction);
    toolbar->addSeparator();
    toolbar->addAction(fitAction);
    toolbar->addAction(zoomInAction);
    toolbar->addAction(zoomOutAction);

    connect(openAction, &QAction::triggered, this, [this] { chooseOpen(); });
    connect(convertAction, &QAction::triggered, this, [this] { chooseConvert(); });
    connect(batchAction, &QAction::triggered, this, [this] { chooseBatch(); });
    connect(quitAction, &QAction::triggered, this, [this] { close(); });
    connect(fitAction, &QAction::triggered, this, [this] { m_view->fitToWindow(); updateStatus(); });
    connect(zoomInAction, &QAction::triggered, this, [this] { m_view->zoomBy(1.15); updateStatus(); });
    connect(zoomOutAction, &QAction::triggered, this, [this] { m_view->zoomBy(1.0 / 1.15); updateStatus(); });
    connect(aboutAction, &QAction::triggered, this, [this] {
        QMessageBox::about(
            this, QStringLiteral("About Amick Pic"),
            QStringLiteral("<b>Amick Pic</b><br>Qt6 image viewer and converter<br>"
                           "License: GPL-3.0-only<br>Contributions require the project CLA."));
    });

    updateStatus();
}

bool MainWindow::openPath(const QString& path) {
    QString error;
    const QImage image = loadImage(path, QSize(2048, 2048), &error);
    if (image.isNull()) {
        QMessageBox::warning(this, QStringLiteral("Open failed"),
                             QStringLiteral("Could not load %1\n\n%2").arg(path, error));
        return false;
    }
    m_currentPath = path;
    m_width = image.width();
    m_height = image.height();
    const FormatInfo* format = findFormatByExtension(path);
    m_currentFormat = format ? format->id : QStringLiteral("unknown");
    m_view->setImage(image);
    setWindowTitle(QStringLiteral("%1 — Amick Pic").arg(QFileInfo(path).fileName()));
    updateStatus();
    return true;
}

void MainWindow::chooseOpen() {
    const QString path = QFileDialog::getOpenFileName(this, QStringLiteral("Open image"), QString(),
                                                      formatFilter(false));
    if (!path.isEmpty()) openPath(path);
}

void MainWindow::chooseConvert() {
    if (m_currentPath.isEmpty()) {
        QMessageBox::information(this, QStringLiteral("Convert"), QStringLiteral("Open an image first."));
        return;
    }
    const QString path = QFileDialog::getSaveFileName(this, QStringLiteral("Convert as"), QString(),
                                                      formatFilter(true));
    if (path.isEmpty()) return;
    QString output = path;
    if (QFileInfo(output).suffix().isEmpty()) output += QStringLiteral(".png");

    ConvertOptions options;
    options.outputPath = output;
    options.quality = 90;
    const ConvertResult result = convertFile(m_currentPath, options);
    if (!result.ok) {
        QMessageBox::warning(this, QStringLiteral("Convert failed"), result.error);
        return;
    }
    QMessageBox::information(this, QStringLiteral("Converted"),
                             QStringLiteral("Saved %1\n%2 × %3")
                                 .arg(output)
                                 .arg(result.size.width())
                                 .arg(result.size.height()));
}

void MainWindow::chooseBatch() {
    BatchDialog dialog(this);
    dialog.exec();
}

void MainWindow::updateStatus() {
    if (m_currentPath.isEmpty()) {
        m_status->setText(QStringLiteral("No image"));
        return;
    }
    m_status->setText(QStringLiteral("%1 × %2  |  %3  |  %4%")
                          .arg(m_width)
                          .arg(m_height)
                          .arg(m_currentFormat)
                          .arg(qRound(m_view->zoom() * 100.0)));
}

} // namespace amickpic
