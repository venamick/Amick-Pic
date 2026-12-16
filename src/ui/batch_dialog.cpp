// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "batch_dialog.h"

#include "batch_worker.h"

#include "../core/format_catalog.h"

#include <QCheckBox>
#include <QCloseEvent>
#include <QComboBox>
#include <QDir>
#include <QFileDialog>
#include <QFileInfo>
#include <QFormLayout>
#include <QGroupBox>
#include <QHBoxLayout>
#include <QHeaderView>
#include <QLabel>
#include <QLineEdit>
#include <QListWidget>
#include <QMessageBox>
#include <QProgressBar>
#include <QPushButton>
#include <QSpinBox>
#include <QTableWidget>
#include <QTableWidgetItem>
#include <QThread>
#include <QVBoxLayout>

#include <algorithm>

namespace amickpic {

BatchDialog::BatchDialog(QWidget* parent) : QDialog(parent) {
    setWindowTitle(QStringLiteral("Batch Convert"));
    resize(920, 720);

    auto* root = new QVBoxLayout(this);

    auto* inputRow = new QHBoxLayout();
    auto* addFiles = new QPushButton(QStringLiteral("Add Files..."), this);
    auto* addFolder = new QPushButton(QStringLiteral("Add Folder..."), this);
    auto* clear = new QPushButton(QStringLiteral("Clear"), this);
    m_inputSummary = new QLabel(QStringLiteral("No inputs"), this);
    inputRow->addWidget(addFiles);
    inputRow->addWidget(addFolder);
    inputRow->addWidget(clear);
    inputRow->addWidget(m_inputSummary, 1);
    root->addLayout(inputRow);

    m_list = new QListWidget(this);
    m_list->setMaximumHeight(150);
    root->addWidget(m_list);

    auto* formBox = new QGroupBox(QStringLiteral("Output"), this);
    auto* form = new QFormLayout(formBox);
    auto* outputRow = new QHBoxLayout();
    m_output = new QLineEdit(formBox);
    auto* browse = new QPushButton(QStringLiteral("Browse..."), formBox);
    outputRow->addWidget(m_output, 1);
    outputRow->addWidget(browse);
    form->addRow(QStringLiteral("Output folder"), outputRow);

    m_format = new QComboBox(formBox);
    for (const FormatInfo& f : formatCatalog()) {
        if (f.canWrite) m_format->addItem(f.displayName, f.id);
    }
    const int webpIndex = m_format->findData(QStringLiteral("webp"));
    if (webpIndex >= 0) m_format->setCurrentIndex(webpIndex);
    form->addRow(QStringLiteral("Format"), m_format);

    m_quality = new QSpinBox(formBox);
    m_quality->setRange(1, 100);
    m_quality->setValue(85);
    form->addRow(QStringLiteral("Quality"), m_quality);

    m_longEdge = new QSpinBox(formBox);
    m_longEdge->setRange(0, 100000);
    m_longEdge->setValue(0);
    m_longEdge->setSuffix(QStringLiteral(" px (0 = original)"));
    form->addRow(QStringLiteral("Long edge"), m_longEdge);

    m_jobs = new QSpinBox(formBox);
    m_jobs->setRange(1, 32);
    m_jobs->setValue(4);
    form->addRow(QStringLiteral("Parallel jobs"), m_jobs);

    m_overwrite = new QCheckBox(QStringLiteral("Overwrite existing outputs"), formBox);
    m_preserveMetadata = new QCheckBox(QStringLiteral("Preserve JPEG EXIF / ICC"), formBox);
    m_preserveMetadata->setChecked(true);
    form->addRow(QString(), m_overwrite);
    form->addRow(QString(), m_preserveMetadata);
    root->addWidget(formBox);

    m_progress = new QProgressBar(this);
    m_progress->setFormat(QStringLiteral("%v / %m"));
    m_progress->setRange(0, 1);
    m_progress->setValue(0);
    root->addWidget(m_progress);
    m_status = new QLabel(QStringLiteral("Ready"), this);
    root->addWidget(m_status);

    m_table = new QTableWidget(this);
    m_table->setColumnCount(3);
    m_table->setHorizontalHeaderLabels(
        {QStringLiteral("Input"), QStringLiteral("State"), QStringLiteral("Error")});
    m_table->horizontalHeader()->setSectionResizeMode(0, QHeaderView::Stretch);
    m_table->horizontalHeader()->setSectionResizeMode(1, QHeaderView::ResizeToContents);
    m_table->horizontalHeader()->setSectionResizeMode(2, QHeaderView::Stretch);
    root->addWidget(m_table, 1);

    auto* buttons = new QHBoxLayout();
    m_start = new QPushButton(QStringLiteral("Start"), this);
    m_cancel = new QPushButton(QStringLiteral("Cancel"), this);
    m_close = new QPushButton(QStringLiteral("Close"), this);
    m_cancel->setEnabled(false);
    buttons->addStretch();
    buttons->addWidget(m_start);
    buttons->addWidget(m_cancel);
    buttons->addWidget(m_close);
    root->addLayout(buttons);

    connect(addFiles, &QPushButton::clicked, this, &BatchDialog::chooseInputs);
    connect(addFolder, &QPushButton::clicked, this, &BatchDialog::chooseInputDirectory);
    connect(clear, &QPushButton::clicked, this, [this] {
        m_inputs.clear();
        m_list->clear();
        m_inputSummary->setText(QStringLiteral("No inputs"));
    });
    connect(browse, &QPushButton::clicked, this, &BatchDialog::chooseOutputDirectory);
    connect(m_start, &QPushButton::clicked, this, &BatchDialog::start);
    connect(m_cancel, &QPushButton::clicked, this, &BatchDialog::cancel);
    connect(m_close, &QPushButton::clicked, this, &QDialog::close);
}

BatchDialog::~BatchDialog() {
    if (m_thread) {
        if (m_cancelFlag) m_cancelFlag->store(true);
        m_thread->quit();
        m_thread->wait(5000);
    }
}

void BatchDialog::chooseInputs() {
    const QString filter = QStringLiteral("Images (*.jpg *.jpeg *.png *.webp *.gif *.bmp *.tif *.tiff *.svg *.svgz);;All files (*)");
    const QStringList files = QFileDialog::getOpenFileNames(this, QStringLiteral("Add inputs"), QString(), filter);
    for (const QString& file : files) {
        if (!m_inputs.contains(file)) {
            m_inputs << file;
            m_list->addItem(file);
        }
    }
    m_inputSummary->setText(QStringLiteral("%1 input(s)").arg(m_inputs.size()));
}

void BatchDialog::chooseInputDirectory() {
    const QString dir = QFileDialog::getExistingDirectory(this, QStringLiteral("Add input folder"));
    if (dir.isEmpty()) return;
    m_inputs << dir;
    m_list->addItem(dir);
    m_inputSummary->setText(QStringLiteral("%1 input(s)").arg(m_inputs.size()));
}

void BatchDialog::chooseOutputDirectory() {
    const QString dir = QFileDialog::getExistingDirectory(this, QStringLiteral("Output folder"));
    if (!dir.isEmpty()) m_output->setText(dir);
}

void BatchDialog::setRunning(bool running) {
    m_running = running;
    m_start->setEnabled(!running);
    m_cancel->setEnabled(running);
    m_close->setEnabled(!running);
    m_output->setEnabled(!running);
    m_format->setEnabled(!running);
    m_quality->setEnabled(!running);
    m_longEdge->setEnabled(!running);
    m_jobs->setEnabled(!running);
    m_overwrite->setEnabled(!running);
    m_preserveMetadata->setEnabled(!running);
}

void BatchDialog::start() {
    if (m_thread) return;
    if (m_inputs.isEmpty()) {
        QMessageBox::information(this, QStringLiteral("Batch"), QStringLiteral("Add at least one input."));
        return;
    }
    if (m_output->text().trimmed().isEmpty()) {
        QMessageBox::information(this, QStringLiteral("Batch"), QStringLiteral("Choose an output folder."));
        return;
    }

    BatchOptions options;
    options.inputs = m_inputs;
    options.outputDir = m_output->text().trimmed();
    options.format = m_format->currentData().toString();
    options.quality = m_quality->value();
    options.maxLongEdge = m_longEdge->value();
    options.jobs = m_jobs->value();
    options.recursive = true;
    options.conflict = m_overwrite->isChecked() ? ConflictPolicy::Overwrite : ConflictPolicy::Rename;
    options.preserveMetadata = m_preserveMetadata->isChecked();

    m_table->setRowCount(0);
    m_progress->setRange(0, 1);
    m_progress->setValue(0);
    m_status->setText(QStringLiteral("Running..."));
    setRunning(true);

    m_cancelFlag = std::make_shared<std::atomic_bool>(false);
    m_worker = new BatchWorker(options, m_cancelFlag);
    m_thread = new QThread(this);
    m_worker->moveToThread(m_thread);
    connect(m_thread, &QThread::started, m_worker, &BatchWorker::run);
    connect(m_worker, &BatchWorker::progress, this, &BatchDialog::onProgress);
    connect(m_worker, &BatchWorker::finished, this, &BatchDialog::onFinished);
    connect(m_thread, &QThread::finished, m_worker, &QObject::deleteLater);
    m_thread->start();
}

void BatchDialog::cancel() {
    if (m_cancelFlag) m_cancelFlag->store(true);
    m_cancel->setEnabled(false);
    m_status->setText(QStringLiteral("Cancelling..."));
}

void BatchDialog::onProgress(int completed, int total) {
    m_progress->setRange(0, total);
    m_progress->setValue(completed);
    m_status->setText(QStringLiteral("%1 / %2 processed").arg(completed).arg(total));
}

void BatchDialog::onFinished() {
    if (!m_worker || !m_thread) return;
    const BatchReport report = m_worker->report();
    m_table->setRowCount(report.items.size());
    for (int i = 0; i < report.items.size(); ++i) {
        const BatchItemResult& item = report.items.at(i);
        m_table->setItem(i, 0, new QTableWidgetItem(item.input));
        m_table->setItem(i, 1, new QTableWidgetItem(item.state));
        m_table->setItem(i, 2, new QTableWidgetItem(item.error));
    }
    m_progress->setRange(0, std::max(1, report.total));
    m_progress->setValue(report.total);
    m_status->setText(QStringLiteral("Done: %1 succeeded, %2 failed, %3 skipped, %4 cancelled")
                          .arg(report.succeeded)
                          .arg(report.failed)
                          .arg(report.skipped)
                          .arg(report.cancelled));

    QThread* thread = m_thread;
    m_thread = nullptr;
    m_worker = nullptr;
    thread->quit();
    thread->wait(5000);
    thread->deleteLater();
    setRunning(false);
}

void BatchDialog::closeEvent(QCloseEvent* event) {
    if (m_running) {
        event->ignore();
        cancel();
        return;
    }
    QDialog::closeEvent(event);
}

} // namespace amickpic
