// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "../ui/main_window.h"

#include <QApplication>
#include <QStringList>

int main(int argc, char** argv) {
    QApplication app(argc, argv);
    app.setApplicationName(QStringLiteral("Amick Pic"));
    app.setApplicationVersion(QStringLiteral("0.1.0"));
    app.setOrganizationName(QStringLiteral("Amick Pic"));

    amickpic::MainWindow window;
    window.show();
    const QStringList args = app.arguments();
    if (args.size() > 1) window.openPath(args.at(1));
    return app.exec();
}
