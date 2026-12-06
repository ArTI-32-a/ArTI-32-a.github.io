import { Common as C } from "@/utils/Common/Common";
import type { createRingMotion } from "./RingMotion";

type Motion = ReturnType<typeof createRingMotion>;

interface Point
{
    x: number;
    y: number;
}

interface RingHit
{
    index: number;
    center: Point;
}

function distance(a: Point, b: Point): number
{
    return Math.hypot(a.x - b.x, a.y - b.y);
}

function angle(point: Point, center: Point): number
{
    return Math.atan2(
        point.y - center.y,
        point.x - center.x,
    ) * 180 / Math.PI;
}

function findRing(
    area: HTMLElement,
    point: Point,
    tolerance: number,
): RingHit | null
{
    let nearest: RingHit | null = null;
    let nearestGap = Infinity;

    for (const svg of area.querySelectorAll<SVGSVGElement>(".contact-ring-svg"))
    {
        const rect = svg.getBoundingClientRect();
        const style = getComputedStyle(svg);

        if (rect.width === 0 || Number(style.opacity) === 0)
        {
            continue;
        }

        const center = {
            x: rect.left + rect.width / 2,
            y: rect.top + rect.height / 2,
        };

        // Menu.astro 给 SVG 留了余量，宽度是环中心线半径的 2.4 倍。
        const radius = rect.width / 2.4;
        const halfWidth = radius * C.INF_RING_THICKNESS_RATIO_P / 2;
        const gap = Math.abs(distance(point, center) - radius);

        if (gap <= halfWidth + tolerance && gap < nearestGap)
        {
            nearestGap = gap;
            nearest = {
                index: Number(style.getPropertyValue("--ring-index")),
                center,
            };
        }
    }

    return nearest;
}

export function createTouchController(
    area: HTMLElement,
    motion: Motion,
    rotateRing: (index: number, delta: number) => void,
)
{
    const fingers = new Map<number, Point>();

    let ring: RingHit | null = null;
    let start: Point = { x: 0, y: 0 };
    let previousAngle: number | null = null;
    let threshold = 0;

    let pinchDistance = 0;
    let pinchRadius = 0;

    let dragging = false;
    let waitForRelease = false;
    let suppressClick = false;

    function reset(): void
    {
        fingers.clear();
        ring = null;
        previousAngle = null;
        dragging = false;
        waitForRelease = false;
        suppressClick = false;
    }

    function onPointerDown(event: PointerEvent): void
    {
        if (event.pointerType !== "touch" || !motion.isOpen || !motion.isReady)
        {
            return;
        }

        const point = { x: event.clientX, y: event.clientY };
        fingers.set(event.pointerId, point);

        if (fingers.size === 1)
        {
            const rem = parseFloat(
                getComputedStyle(document.documentElement).fontSize,
            );

            threshold = rem * 0.5;
            start = point;
            ring = findRing(area, point, rem * 0.75);
            previousAngle = ring ? angle(point, ring.center) : null;
            dragging = false;
            suppressClick = false;
            return;
        }

        // 第二根手指落下，结束单指旋转。
        ring = null;
        suppressClick = true;

        if (waitForRelease || fingers.size > 2)
        {
            waitForRelease = true;
            return;
        }

        const [a, b] = Array.from(fingers.values());

        pinchDistance = Math.max(1, distance(a, b));
        pinchRadius = motion.outerRadius;
    }

    function onPointerMove(event: PointerEvent): void
    {
        if (
            !fingers.has(event.pointerId) ||
            waitForRelease ||
            !motion.isOpen ||
            !motion.isReady
        )
        {
            return;
        }

        const point = { x: event.clientX, y: event.clientY };
        fingers.set(event.pointerId, point);

        if (fingers.size === 2)
        {
            const [a, b] = Array.from(fingers.values());
            const ratio = distance(a, b) / pinchDistance;

            motion.setOuterRadius(pinchRadius * ratio);
            return;
        }

        if (!dragging && distance(point, start) < threshold)
        {
            return;
        }

        dragging = true;
        suppressClick = true;

        if (!ring)
        {
            return;
        }

        // 靠近圆心时，微小位移也可能产生很大的角度变化。
        if (distance(point, ring.center) < threshold)
        {
            previousAngle = null;
            return;
        }

        const currentAngle = angle(point, ring.center);

        if (previousAngle !== null)
        {
            const delta = (currentAngle - previousAngle + 540) % 360 - 180;
            rotateRing(ring.index, delta);
        }

        previousAngle = currentAngle;
    }

    function onPointerEnd(event: PointerEvent): void
    {
        if (!fingers.delete(event.pointerId))
        {
            return;
        }

        // 双指松开一根后，等剩下的手指也离开。
        waitForRelease = fingers.size > 0;

        if (!waitForRelease)
        {
            ring = null;
            dragging = false;
        }
    }

    function onClick(event: MouseEvent): void
    {
        if (!suppressClick || event.detail === 0)
        {
            return;
        }

        if (event instanceof PointerEvent && event.pointerType !== "touch")
        {
            return;
        }

        // 拦住拖动结束后浏览器可能补发的点击。
        event.preventDefault();
        event.stopImmediatePropagation();
    }

    return { onPointerDown, onPointerMove, onPointerEnd, onClick, reset };
}

