// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include "../core/batch.h"

#include <QObject>

#include <atomic>
#include <memory>

namespace amickpic {

class BatchWorker : public QObject {
    Q_OBJECT
public:
    BatchWorker(BatchOptions options, std::shared_ptr<std::atomic_bool> cancel,
                QObject* parent = nullptr);

    const BatchReport& report() const { return m_report; }

public slots:
    void run();

signals:
    void progress(int completed, int total);
    void finished();

private:
    BatchOptions m_options;
    std::shared_ptr<std::atomic_bool> m_cancel;
    BatchReport m_report;
};

} // namespace amickpic
