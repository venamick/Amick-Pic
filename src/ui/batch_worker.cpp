// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "batch_worker.h"

namespace amickpic {

BatchWorker::BatchWorker(BatchOptions options, std::shared_ptr<std::atomic_bool> cancel,
                         QObject* parent)
    : QObject(parent), m_options(std::move(options)), m_cancel(std::move(cancel)) {}

void BatchWorker::run() {
    m_report = runBatch(m_options, [this](int completed, int total) {
        emit progress(completed, total);
    }, m_cancel);
    emit finished();
}

} // namespace amickpic
