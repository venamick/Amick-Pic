// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include <QMainWindow>
#include <QString>

class QLabel;

namespace amickpic {

class ImageView;

class MainWindow : public QMainWindow {
public:
    explicit MainWindow(QWidget* parent = nullptr);

    bool openPath(const QString& path);

private:
    void chooseOpen();
    void chooseConvert();
    void chooseBatch();
    void updateStatus();

    ImageView* m_view = nullptr;
    QLabel* m_status = nullptr;
    QString m_currentPath;
    QString m_currentFormat;
    int m_width = 0;
    int m_height = 0;
};

} // namespace amickpic
