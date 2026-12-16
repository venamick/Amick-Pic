// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "../src/core/image_io.h"
#include "../src/ui/batch_dialog.h"
#include "../src/ui/main_window.h"

#include <QApplication>
#include <QDir>
#include <QFile>
#include <QGuiApplication>
#include <QImage>
#include <QTest>
#include <QUuid>

class UiTests : public QObject {
    Q_OBJECT

private slots:
    void openPath() {
        const QString name = QStringLiteral("amickpic-ui-tests-") +
                             QUuid::createUuid().toString(QUuid::WithoutBraces);
        QString dir = QDir(QDir::tempPath()).filePath(name);
        if (!QDir().mkpath(dir)) {
            dir = QDir(QDir::currentPath()).filePath(name);
            QDir().mkpath(dir);
        }
        QImage image(48, 32, QImage::Format_RGB32);
        image.fill(Qt::red);
        const QString path = QDir(dir).filePath(QStringLiteral("sample.png"));
        QString error;
        QVERIFY2(amickpic::saveImage(image, path, QStringLiteral("png"), -1, &error),
                 qPrintable(error));

        amickpic::MainWindow window;
        QVERIFY2(window.openPath(path), qPrintable(error));
        QVERIFY(window.windowTitle().contains(QStringLiteral("sample.png")));
        QDir(dir).removeRecursively();
    }

    void batchDialogConstructs() {
        amickpic::BatchDialog dialog;
        QCOMPARE(dialog.windowTitle(), QStringLiteral("Batch Convert"));
    }
};

int main(int argc, char** argv) {
    QApplication app(argc, argv);
    UiTests tests;
    return QTest::qExec(&tests, argc, argv);
}

#include "tst_ui.moc"
