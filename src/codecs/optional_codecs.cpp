// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "optional_codecs.h"

#include <QColor>
#include <QFile>
#include <QString>

#include <algorithm>
#include <cmath>
#include <cstring>
#include <exception>
#include <vector>

#if AMICKPIC_WITH_HEIF
#  include <libheif/heif.h>
#endif
#if AMICKPIC_WITH_AVIF
#  include <avif/avif.h>
#endif
#if AMICKPIC_WITH_JXL
#  include <jxl/decode.h>
#endif
#if AMICKPIC_WITH_RAW
#  include <libraw/libraw.h>
#endif
#if AMICKPIC_WITH_EXR
#  include <ImfRgbaFile.h>
#  include <ImfArray.h>
#endif

#ifndef AMICKPIC_WITH_HEIF
#  define AMICKPIC_WITH_HEIF 0
#endif
#ifndef AMICKPIC_WITH_AVIF
#  define AMICKPIC_WITH_AVIF 0
#endif
#ifndef AMICKPIC_WITH_JXL
#  define AMICKPIC_WITH_JXL 0
#endif
#ifndef AMICKPIC_WITH_RAW
#  define AMICKPIC_WITH_RAW 0
#endif
#ifndef AMICKPIC_WITH_EXR
#  define AMICKPIC_WITH_EXR 0
#endif

namespace amickpic {

static QString message(const char* prefix, const char* detail) {
    QString s = QString::fromUtf8(prefix);
    if (detail && *detail) s += QStringLiteral(": ") + QString::fromUtf8(detail);
    return s;
}

// ---------------------------------------------------------------------------
// HEIF / HEIC
// ---------------------------------------------------------------------------
#if AMICKPIC_WITH_HEIF
static QString heifMessage(const heif_error& e) {
    QString s = QString::fromUtf8(e.message ? e.message : "unknown HEIF error");
    return s + QStringLiteral(" (code=%1, subcode=%2)").arg(int(e.code)).arg(int(e.subcode));
}

QImage decodeHeif(const QString& path, QString* error) {
    heif_context* ctx = heif_context_alloc();
    if (!ctx) {
        if (error) *error = QStringLiteral("heif_context_alloc failed");
        return {};
    }
    heif_error e = heif_context_read_from_file(ctx, path.toUtf8().constData(), nullptr);
    if (e.code != heif_error_Ok) {
        if (error) *error = heifMessage(e);
        heif_context_free(ctx);
        return {};
    }
    heif_image_handle* handle = nullptr;
    e = heif_context_get_primary_image_handle(ctx, &handle);
    if (e.code != heif_error_Ok) {
        if (error) *error = heifMessage(e);
        heif_context_free(ctx);
        return {};
    }
    const bool alpha = heif_image_handle_has_alpha_channel(handle) != 0;
    const heif_chroma chroma = alpha ? heif_chroma_interleaved_RGBA : heif_chroma_interleaved_RGB;
    heif_image* image = nullptr;
    e = heif_decode_image(handle, &image, heif_colorspace_RGB, chroma, nullptr);
    if (e.code != heif_error_Ok || !image) {
        if (error) *error = heifMessage(e);
        heif_image_handle_release(handle);
        heif_context_free(ctx);
        return {};
    }
    const int w = heif_image_get_width(image, heif_channel_interleaved);
    const int h = heif_image_get_height(image, heif_channel_interleaved);
    const int channels = alpha ? 4 : 3;
    int stride = 0;
    const uint8_t* src = heif_image_get_plane_readonly(image, heif_channel_interleaved, &stride);
    if (!src || w <= 0 || h <= 0) {
        if (error) *error = QStringLiteral("HEIF image has no interleaved plane");
        heif_image_release(image);
        heif_image_handle_release(handle);
        heif_context_free(ctx);
        return {};
    }
    QImage out(w, h, alpha ? QImage::Format_RGBA8888 : QImage::Format_RGB888);
    for (int y = 0; y < h; ++y) {
        std::memcpy(out.scanLine(y), src + y * stride, size_t(w) * size_t(channels));
    }
    heif_image_release(image);
    heif_image_handle_release(handle);
    heif_context_free(ctx);
    return out;
}

bool encodeHeif(const QImage& input, const QString& path, QString* error) {
    QImage image = input.convertToFormat(QImage::Format_RGB888);
    if (image.isNull()) {
        if (error) *error = QStringLiteral("empty image");
        return false;
    }
    heif_context* ctx = heif_context_alloc();
    if (!ctx) {
        if (error) *error = QStringLiteral("heif_context_alloc failed");
        return false;
    }
    heif_image* heifImage = nullptr;
    heif_error e = heif_image_create(image.width(), image.height(),
                                     heif_colorspace_RGB, heif_chroma_interleaved_RGB, &heifImage);
    if (e.code != heif_error_Ok) {
        if (error) *error = heifMessage(e);
        heif_context_free(ctx);
        return false;
    }
    e = heif_image_add_plane(heifImage, heif_channel_interleaved,
                             image.width(), image.height(), 8);
    if (e.code != heif_error_Ok) {
        if (error) *error = heifMessage(e);
        heif_image_release(heifImage);
        heif_context_free(ctx);
        return false;
    }
    int stride = 0;
    uint8_t* dst = heif_image_get_plane(heifImage, heif_channel_interleaved, &stride);
    for (int y = 0; y < image.height(); ++y) {
        std::memcpy(dst + y * stride, image.constScanLine(y), size_t(image.width()) * 3);
    }
    heif_encoder* encoder = nullptr;
    e = heif_context_get_encoder_for_format(ctx, heif_compression_HEVC, &encoder);
    if (e.code != heif_error_Ok || !encoder) {
        if (error) *error = heifMessage(e);
        heif_image_release(heifImage);
        heif_context_free(ctx);
        return false;
    }
    heif_encoder_set_lossy_quality(encoder, 80);
    heif_image_handle* handle = nullptr;
    e = heif_context_encode_image(ctx, heifImage, encoder, nullptr, &handle);
    if (e.code != heif_error_Ok) {
        if (error) *error = heifMessage(e);
        heif_encoder_release(encoder);
        heif_image_release(heifImage);
        heif_context_free(ctx);
        return false;
    }
    e = heif_context_write_to_file(ctx, path.toUtf8().constData());
    if (e.code != heif_error_Ok) {
        if (error) *error = heifMessage(e);
        if (handle) heif_image_handle_release(handle);
        heif_encoder_release(encoder);
        heif_image_release(heifImage);
        heif_context_free(ctx);
        return false;
    }
    if (handle) heif_image_handle_release(handle);
    heif_encoder_release(encoder);
    heif_image_release(heifImage);
    heif_context_free(ctx);
    return true;
}
#else
QImage decodeHeif(const QString&, QString* error) {
    if (error) *error = QStringLiteral("not compiled");
    return {};
}
bool encodeHeif(const QImage&, const QString&, QString* error) {
    if (error) *error = QStringLiteral("not compiled");
    return false;
}
#endif

// ---------------------------------------------------------------------------
// AVIF
// ---------------------------------------------------------------------------
#if AMICKPIC_WITH_AVIF
QImage decodeAvif(const QString& path, QString* error) {
    avifDecoder* decoder = avifDecoderCreate();
    if (!decoder) {
        if (error) *error = QStringLiteral("avifDecoderCreate failed");
        return {};
    }
    avifResult r = avifDecoderSetIOFile(decoder, path.toUtf8().constData());
    if (r != AVIF_RESULT_OK) {
        if (error) *error = QString::fromUtf8(avifResultToString(r));
        avifDecoderDestroy(decoder);
        return {};
    }
    r = avifDecoderParse(decoder);
    if (r != AVIF_RESULT_OK) {
        if (error) *error = QString::fromUtf8(avifResultToString(r));
        avifDecoderDestroy(decoder);
        return {};
    }
    r = avifDecoderNextImage(decoder);
    if (r != AVIF_RESULT_OK) {
        if (error) *error = QString::fromUtf8(avifResultToString(r));
        avifDecoderDestroy(decoder);
        return {};
    }
    avifRGBImage rgb;
    avifRGBImageSetDefaults(&rgb, decoder->image);
    rgb.format = AVIF_RGB_FORMAT_RGBA;
    rgb.depth = 8;
    r = avifRGBImageAllocatePixels(&rgb);
    if (r != AVIF_RESULT_OK) {
        if (error) *error = QString::fromUtf8(avifResultToString(r));
        avifDecoderDestroy(decoder);
        return {};
    }
    r = avifImageYUVToRGB(decoder->image, &rgb);
    if (r != AVIF_RESULT_OK) {
        if (error) *error = QString::fromUtf8(avifResultToString(r));
        avifRGBImageFreePixels(&rgb);
        avifDecoderDestroy(decoder);
        return {};
    }
    QImage out(int(rgb.width), int(rgb.height), QImage::Format_RGBA8888);
    for (int y = 0; y < int(rgb.height); ++y) {
        std::memcpy(out.scanLine(y), rgb.pixels + size_t(y) * rgb.rowBytes,
                    size_t(rgb.width) * 4);
    }
    avifRGBImageFreePixels(&rgb);
    avifDecoderDestroy(decoder);
    return out;
}
#else
QImage decodeAvif(const QString&, QString* error) {
    if (error) *error = QStringLiteral("not compiled");
    return {};
}
#endif

// ---------------------------------------------------------------------------
// JPEG XL
// ---------------------------------------------------------------------------
#if AMICKPIC_WITH_JXL
QImage decodeJxl(const QString& path, QString* error) {
    QFile f(path);
    if (!f.open(QIODevice::ReadOnly)) {
        if (error) *error = QStringLiteral("cannot open file");
        return {};
    }
    const QByteArray bytes = f.readAll();
    if (bytes.isEmpty()) {
        if (error) *error = QStringLiteral("empty file");
        return {};
    }
    JxlDecoder* dec = JxlDecoderCreate(nullptr);
    if (!dec) {
        if (error) *error = QStringLiteral("JxlDecoderCreate failed");
        return {};
    }
    JxlDecoderSubscribeEvents(dec, JXL_DEC_BASIC_INFO | JXL_DEC_FULL_IMAGE);
    if (JxlDecoderSetInput(dec, reinterpret_cast<const uint8_t*>(bytes.constData()), size_t(bytes.size())) != JXL_DEC_SUCCESS) {
        if (error) *error = QStringLiteral("JxlDecoderSetInput failed");
        JxlDecoderDestroy(dec);
        return {};
    }
    JxlDecoderCloseInput(dec);

    JxlBasicInfo info{};
    JxlPixelFormat format{4, JXL_TYPE_UINT8, JXL_NATIVE_ENDIAN, 0};
    std::vector<uint8_t> pixels;
    int width = 0, height = 0;
    bool fullImage = false;
    for (;;) {
        const JxlDecoderStatus st = JxlDecoderProcessInput(dec);
        if (st == JXL_DEC_BASIC_INFO) {
            if (JxlDecoderGetBasicInfo(dec, &info) != JXL_DEC_SUCCESS) {
                if (error) *error = QStringLiteral("JxlDecoderGetBasicInfo failed");
                break;
            }
            width = int(info.xsize);
            height = int(info.ysize);
            continue;
        }
        if (st == JXL_DEC_NEED_IMAGE_OUT_BUFFER) {
            size_t size = 0;
            if (JxlDecoderImageOutBufferSize(dec, &format, &size) != JXL_DEC_SUCCESS) {
                if (error) *error = QStringLiteral("JxlDecoderImageOutBufferSize failed");
                break;
            }
            pixels.resize(size);
            if (JxlDecoderSetImageOutBuffer(dec, &format, pixels.data(), pixels.size()) != JXL_DEC_SUCCESS) {
                if (error) *error = QStringLiteral("JxlDecoderSetImageOutBuffer failed");
                break;
            }
            continue;
        }
        if (st == JXL_DEC_FULL_IMAGE) {
            fullImage = true;
            break;
        }
        if (st == JXL_DEC_SUCCESS) break;
        if (st == JXL_DEC_NEED_MORE_INPUT) {
            if (error) *error = QStringLiteral("incomplete JPEG XL input");
            break;
        }
        if (st == JXL_DEC_ERROR) {
            if (error) *error = QStringLiteral("JXL decode error");
            break;
        }
    }
    JxlDecoderDestroy(dec);
    if (!fullImage || width <= 0 || height <= 0 || pixels.size() < size_t(width) * size_t(height) * 4) {
        if (error && error->isEmpty()) *error = QStringLiteral("JXL produced no image");
        return {};
    }
    QImage out(width, height, QImage::Format_RGBA8888);
    for (int y = 0; y < height; ++y) {
        std::memcpy(out.scanLine(y), pixels.data() + size_t(y) * size_t(width) * 4, size_t(width) * 4);
    }
    return out;
}
#else
QImage decodeJxl(const QString&, QString* error) {
    if (error) *error = QStringLiteral("not compiled");
    return {};
}
#endif

// ---------------------------------------------------------------------------
// RAW (LibRaw)
// ---------------------------------------------------------------------------
#if AMICKPIC_WITH_RAW
QImage decodeRaw(const QString& path, QString* error) {
    LibRaw raw;
    int ret = raw.open_file(path.toUtf8().constData());
    if (ret != LIBRAW_SUCCESS) {
        if (error) *error = QString::fromUtf8(libraw_strerror(ret));
        return {};
    }
    raw.imgdata.params.use_camera_wb = 1;
    raw.imgdata.params.output_bps = 8;
    raw.imgdata.params.no_auto_bright = 1;
    ret = raw.unpack();
    if (ret != LIBRAW_SUCCESS) {
        if (error) *error = QString::fromUtf8(libraw_strerror(ret));
        return {};
    }
    ret = raw.dcraw_process();
    if (ret != LIBRAW_SUCCESS) {
        if (error) *error = QString::fromUtf8(libraw_strerror(ret));
        return {};
    }
    libraw_processed_image_t* img = raw.dcraw_make_mem_image(&ret);
    if (!img || ret != LIBRAW_SUCCESS || img->type != LIBRAW_IMAGE_BITMAP || img->colors != 3) {
        if (error) *error = (img ? QStringLiteral("unexpected LibRaw output") : QString::fromUtf8(libraw_strerror(ret)));
        if (img) raw.dcraw_clear_mem(img);
        return {};
    }
    QImage out(int(img->width), int(img->height), QImage::Format_RGB888);
    for (int y = 0; y < int(img->height); ++y) {
        std::memcpy(out.scanLine(y), img->data + size_t(y) * size_t(img->width) * 3,
                    size_t(img->width) * 3);
    }
    raw.dcraw_clear_mem(img);
    return out;
}
#else
QImage decodeRaw(const QString&, QString* error) {
    if (error) *error = QStringLiteral("not compiled");
    return {};
}
#endif

// ---------------------------------------------------------------------------
// OpenEXR
// ---------------------------------------------------------------------------
#if AMICKPIC_WITH_EXR
QImage decodeExr(const QString& path, QString* error) {
    try {
        Imf::RgbaInputFile file(path.toUtf8().constData());
        Imath::Box2i dw = file.dataWindow();
        const int width = dw.max.x - dw.min.x + 1;
        const int height = dw.max.y - dw.min.y + 1;
        if (width <= 0 || height <= 0) {
            if (error) *error = QStringLiteral("empty EXR data window");
            return {};
        }
        Imf::Array2D<Imf::Rgba> pixels(height, width);
        file.setFrameBuffer(&pixels[0][0] - dw.min.x - dw.min.y * width, 1, width);
        file.readPixels(dw.min.y, dw.max.y);
        QImage out(width, height, QImage::Format_RGB888);
        for (int y = 0; y < height; ++y) {
            for (int x = 0; x < width; ++x) {
                const Imf::Rgba& p = pixels[y][x];
                auto toByte = [](float v) {
                    v = std::max(0.0f, v);
                    v = std::pow(v, 1.0f / 2.2f);
                    return uint8_t(std::min(255.0f, v * 255.0f + 0.5f));
                };
                out.setPixelColor(x, y, QColor(toByte(float(p.r)), toByte(float(p.g)), toByte(float(p.b))));
            }
        }
        return out;
    } catch (const std::exception& e) {
        if (error) *error = QString::fromUtf8(e.what());
        return {};
    }
}
#else
QImage decodeExr(const QString&, QString* error) {
    if (error) *error = QStringLiteral("not compiled");
    return {};
}
#endif

}
