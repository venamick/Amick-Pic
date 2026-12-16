// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "image_view.h"

#include <QColor>
#include <QFrame>
#include <QGraphicsPixmapItem>
#include <QGraphicsScene>
#include <QPainter>
#include <QPixmap>
#include <QResizeEvent>
#include <QWheelEvent>

namespace amickpic {

ImageView::ImageView(QWidget* parent) : QGraphicsView(parent) {
    m_scene = new QGraphicsScene(this);
    setScene(m_scene);
    setDragMode(QGraphicsView::ScrollHandDrag);
    setTransformationAnchor(QGraphicsView::AnchorUnderMouse);
    setResizeAnchor(QGraphicsView::AnchorViewCenter);
    setRenderHint(QPainter::SmoothPixmapTransform, true);
    setBackgroundBrush(QColor(32, 34, 38));
    setFrameShape(QFrame::NoFrame);
}

void ImageView::setImage(const QImage& image) {
    m_scene->clear();
    m_item = image.isNull() ? nullptr : m_scene->addPixmap(QPixmap::fromImage(image));
    if (m_item) {
        m_scene->setSceneRect(m_item->boundingRect());
        fitToWindow();
    }
}

void ImageView::clearImage() {
    m_scene->clear();
    m_item = nullptr;
    m_zoom = 1.0;
    m_fitMode = true;
}

void ImageView::fitToWindow() {
    if (!m_item) return;
    fitInView(m_item, Qt::KeepAspectRatio);
    m_zoom = transform().m11();
    m_fitMode = true;
}

void ImageView::zoomBy(double factor) {
    if (!m_item) return;
    const double next = m_zoom * factor;
    if (next < 0.02 || next > 32.0) return;
    scale(factor, factor);
    m_zoom = next;
    m_fitMode = false;
}

bool ImageView::hasImage() const {
    return m_item != nullptr;
}

void ImageView::wheelEvent(QWheelEvent* event) {
    if (!m_item) {
        QGraphicsView::wheelEvent(event);
        return;
    }
    const int delta = event->angleDelta().y();
    if (delta != 0) {
        zoomBy(delta > 0 ? 1.15 : 1.0 / 1.15);
        event->accept();
        return;
    }
    QGraphicsView::wheelEvent(event);
}

void ImageView::resizeEvent(QResizeEvent* event) {
    QGraphicsView::resizeEvent(event);
    if (m_fitMode && m_item) fitToWindow();
}

} // namespace amickpic
