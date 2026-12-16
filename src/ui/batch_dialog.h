// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include <QDialog>
#include <QStringList>

#include <atomic>
#include <memory>

class QCheckBox;
class QCloseEvent;
class QComboBox;
class QLabel;
class QLineEdit;
class QListWidget;
class QProgressBar;
class QPushButton;
class QSpinBox;
class QTableWidget;
class QThread;

namespace amickpic {

class BatchWorker;

class BatchDialog : public QDialog {
    Q_OBJECT
public:
    explicit BatchDialog(QWidget* parent = nullptr);
    ~BatchDialog() override;

protected:
    void closeEvent(QCloseEvent* event) override;

private slots:
    void chooseInputs();
    void chooseInputDirectory();
    void chooseOutputDirectory();
    void start();
    void cancel();
    void onProgress(int completed, int total);
    void onFinished();

private:
    void setRunning(bool running);

    QStringList m_inputs;
    QLineEdit* m_output = nullptr;
    QComboBox* m_format = nullptr;
    QSpinBox* m_quality = nullptr;
    QSpinBox* m_longEdge = nullptr;
    QSpinBox* m_jobs = nullptr;
    QCheckBox* m_overwrite = nullptr;
    QCheckBox* m_preserveMetadata = nullptr;
    QPushButton* m_start = nullptr;
    QPushButton* m_cancel = nullptr;
    QPushButton* m_close = nullptr;
    QLabel* m_status = nullptr;
    QLabel* m_inputSummary = nullptr;
    QProgressBar* m_progress = nullptr;
    QTableWidget* m_table = nullptr;
    QListWidget* m_list = nullptr;
    QThread* m_thread = nullptr;
    BatchWorker* m_worker = nullptr;
    std::shared_ptr<std::atomic_bool> m_cancelFlag;
    bool m_running = false;
};

} // namespace amickpic
