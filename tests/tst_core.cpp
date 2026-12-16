// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "../src/core/batch.h"
#include "../src/core/conversion.h"
#include "../src/core/format_catalog.h"
#include "../src/core/image_io.h"
#include "../src/core/metadata.h"
#include "../src/core/presets.h"

#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QGuiApplication>
#include <QImage>
#include <QJsonArray>
#include <QJsonObject>
#include <QTest>
#include <QUuid>

namespace {

class TestDir {
public:
    TestDir() {
        const QString name = QStringLiteral("amickpic-tests-") +
                             QUuid::createUuid().toString(QUuid::WithoutBraces);
        m_path = QDir(QDir::tempPath()).filePath(name);
        if (!QDir().mkpath(m_path)) {
            m_path = QDir(QDir::currentPath()).filePath(name);
            QDir().mkpath(m_path);
        }
    }
    ~TestDir() { QDir(m_path).removeRecursively(); }
    bool isValid() const { return QDir(m_path).exists(); }
    QString filePath(const QString& name) const { return QDir(m_path).filePath(name); }

private:
    QString m_path;
};

QString writeFile(const TestDir& dir, const QString& name, const QByteArray& data) {
    const QString path = dir.filePath(name);
    QFile f(path);
    if (f.open(QIODevice::WriteOnly)) f.write(data);
    return path;
}

} // namespace

class CoreTests : public QObject {
    Q_OBJECT

private slots:
    void catalog() {
        const QVector<amickpic::FormatInfo> formats = amickpic::formatCatalog();
        QVERIFY(!formats.isEmpty());
        const amickpic::FormatInfo* svg = amickpic::findFormatByExtension(QStringLiteral("a.svg"));
        QVERIFY(svg);
        QCOMPARE(svg->id, QStringLiteral("svg"));
        QVERIFY(svg->canRead);
        QVERIFY(!svg->canWrite);

        const amickpic::FormatInfo* jpeg = amickpic::findFormatById(QStringLiteral("jpeg"));
        QVERIFY(jpeg);
        QVERIFY(jpeg->canRead);
        QVERIFY(jpeg->canWrite);
    }

    void svgSecurity() {
        TestDir dir;
        QVERIFY(dir.isValid());
        const QString simple = writeFile(
            dir, QStringLiteral("simple.svg"),
            QByteArrayLiteral("<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"10\">"
                              "<rect width=\"20\" height=\"10\" fill=\"red\"/></svg>"));
        const QString xxe = writeFile(
            dir, QStringLiteral("xxe.svg"),
            QByteArrayLiteral("<!DOCTYPE svg [<!ENTITY xxe SYSTEM \"file:///etc/passwd\">]>"
                              "<svg xmlns=\"http://www.w3.org/2000/svg\">&xxe;</svg>"));

        QString error;
        const QImage ok = amickpic::loadImage(simple, QSize(), &error);
        QVERIFY(!ok.isNull());
        const QImage rejected = amickpic::loadImage(xxe, QSize(), &error);
        QVERIFY(rejected.isNull());
        QVERIFY(error.contains(QStringLiteral("SVG rejected")));
    }

    void truncatedJpeg() {
        TestDir dir;
        QVERIFY(dir.isValid());
        QImage image(96, 64, QImage::Format_RGB32);
        image.fill(Qt::blue);
        const QString good = dir.filePath(QStringLiteral("good.jpg"));
        QString error;
        QVERIFY(amickpic::saveImage(image, good, QStringLiteral("jpeg"), 90, &error));

        QFile f(good);
        QVERIFY(f.open(QIODevice::ReadOnly));
        QByteArray bytes = f.readAll();
        f.close();
        QVERIFY(bytes.size() > 200);
        bytes.truncate(bytes.size() * 2 / 3);
        const QString bad = writeFile(dir, QStringLiteral("bad.jpg"), bytes);
        const QImage result = amickpic::loadImage(bad, QSize(), &error);
        QVERIFY(result.isNull());
    }

    void metadataRoundTrip() {
        TestDir dir;
        QVERIFY(dir.isValid());
        const QString input = QStringLiteral(AMICKPIC_TEST_DATA_DIR "/orientation_6.jpg");
        const amickpic::ImageMetadata inputMeta = amickpic::readMetadata(input);
        QVERIFY(inputMeta.hasExif());
        QVERIFY(inputMeta.exif.size() > 26);
        // Fixture IFD0 is big-endian; orientation value 6 is at byte 24.
        QCOMPARE(inputMeta.exif.mid(24, 2), QByteArray("\x00\x06", 2));

        amickpic::ConvertOptions options;
        options.outputPath = dir.filePath(QStringLiteral("oriented.jpg"));
        const amickpic::ConvertResult result = amickpic::convertFile(input, options);
        QVERIFY2(result.ok, qPrintable(result.error));
        const amickpic::ImageMetadata outputMeta = amickpic::readMetadata(options.outputPath);
        QVERIFY(outputMeta.hasExif());
        QCOMPARE(outputMeta.exif.mid(24, 2), QByteArray("\x00\x01", 2));
    }

    void iccRoundTrip() {
        TestDir dir;
        QVERIFY(dir.isValid());
        const QString input = QStringLiteral(AMICKPIC_TEST_DATA_DIR "/icc.jpg");
        const amickpic::ImageMetadata inputMeta = amickpic::readMetadata(input);
        QVERIFY(inputMeta.hasIcc());

        amickpic::ConvertOptions options;
        options.outputPath = dir.filePath(QStringLiteral("icc-roundtrip.jpg"));
        const amickpic::ConvertResult result = amickpic::convertFile(input, options);
        QVERIFY2(result.ok, qPrintable(result.error));
        const amickpic::ImageMetadata outputMeta = amickpic::readMetadata(options.outputPath);
        QVERIFY(outputMeta.hasIcc());
    }

    void batchAndPresets() {
        TestDir dir;
        QVERIFY(dir.isValid());
        QImage image(64, 48, QImage::Format_RGB32);
        image.fill(Qt::cyan);
        QString error;
        for (const char* name : {"a.png", "b.png", "c.jpg"}) {
            QVERIFY2(amickpic::saveImage(image, dir.filePath(QString::fromLatin1(name)),
                                         QString::fromLatin1(name).endsWith(QStringLiteral("jpg"))
                                             ? QStringLiteral("jpeg")
                                             : QStringLiteral("png"),
                                         90, &error),
                     qPrintable(error));
        }

        amickpic::BatchOptions options;
        options.inputs = {dir.filePath(QStringLiteral("a.png")), dir.filePath(QStringLiteral("b.png")),
                          dir.filePath(QStringLiteral("c.jpg"))};
        options.outputDir = dir.filePath(QStringLiteral("out"));
        options.format = QStringLiteral("webp");
        options.quality = 80;
        options.jobs = 2;
        const amickpic::BatchReport report = amickpic::runBatch(options);
        QCOMPARE(report.total, 3);
        QCOMPARE(report.succeeded, 3);
        QCOMPARE(report.failed, 0);
        QVERIFY(QFileInfo::exists(dir.filePath(QStringLiteral("out/a.webp"))));
        QVERIFY(QFileInfo::exists(dir.filePath(QStringLiteral("out/b.webp"))));
        QVERIFY(QFileInfo::exists(dir.filePath(QStringLiteral("out/c.webp"))));

        const amickpic::BatchReport renamed = amickpic::runBatch(options);
        QCOMPARE(renamed.succeeded, 3);
        QVERIFY(QFileInfo::exists(dir.filePath(QStringLiteral("out/a-1.webp"))));

        amickpic::BatchOptions dry = options;
        dry.dryRun = true;
        dry.outputDir = dir.filePath(QStringLiteral("dry-out"));
        const amickpic::BatchReport planned = amickpic::runBatch(dry);
        QCOMPARE(planned.planned, 3);
        QVERIFY(!QDir(dry.outputDir).exists());

        const QJsonObject json = amickpic::batchReportToJson(report);
        QCOMPARE(json["summary"].toObject()["succeeded"].toInt(), 3);
        QVERIFY(amickpic::batchReportToCsv(report).contains(QStringLiteral("a.png")));

        const amickpic::Preset* preset = amickpic::findPreset(QStringLiteral("web"));
        QVERIFY(preset);
        QCOMPARE(preset->format, QStringLiteral("webp"));
        QVERIFY(amickpic::batchReportToJson(report)["items"].toArray().size() == 3);
    }

    void conversion() {
        TestDir dir;
        QVERIFY(dir.isValid());
        QImage image(80, 40, QImage::Format_RGB32);
        image.fill(Qt::green);
        const QString source = dir.filePath(QStringLiteral("source.png"));
        QString error;
        QVERIFY(amickpic::saveImage(image, source, QStringLiteral("png"), -1, &error));

        amickpic::ConvertOptions options;
        options.outputPath = dir.filePath(QStringLiteral("out.webp"));
        options.maxLongEdge = 32;
        options.quality = 80;
        const amickpic::ConvertResult result = amickpic::convertFile(source, options);
        QVERIFY2(result.ok, qPrintable(result.error));
        QVERIFY(QFileInfo::exists(options.outputPath));
        QCOMPARE(result.size.width(), 32);
        QCOMPARE(result.size.height(), 16);

        const amickpic::ImageInfo info = amickpic::probeImage(options.outputPath);
        QVERIFY2(info.ok, qPrintable(info.error));
        QCOMPARE(info.size.width(), 32);
    }
};

int main(int argc, char** argv) {
    QGuiApplication app(argc, argv);
    CoreTests tests;
    return QTest::qExec(&tests, argc, argv);
}

#include "tst_core.moc"
