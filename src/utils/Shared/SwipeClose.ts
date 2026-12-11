export function bindSwipeClose(
    panel: HTMLElement,
    direction: "left" | "right",
    onClose: () => void,
): void
{
    const mobile = window.matchMedia(
        "(max-width: 48rem), (max-height: 32rem) and (pointer: coarse)"
    );

    let touchId: number | null = null;
    let startX = 0;
    let startY = 0;

    panel.addEventListener("touchstart", (event) =>
    {
        touchId = null;

        if (!mobile.matches || event.touches.length !== 1) return;

        const touch = event.touches[0];
        touchId = touch.identifier;
        startX = touch.clientX;
        startY = touch.clientY;
    }, { passive: true });

    panel.addEventListener("touchmove", (event) =>
    {
        if (touchId === null) return;

        const touch = event.touches[0];

        if (event.touches.length !== 1 || touch.identifier !== touchId)
        {
            touchId = null;
            return;
        }

        const dx = Math.abs(touch.clientX - startX);
        const dy = Math.abs(touch.clientY - startY);

        // 已经开始纵向阅读，这一趟手势就交给滚动条。
        if (dy > 8 && dy > dx)
        {
            touchId = null;
        }
    }, { passive: true });

    panel.addEventListener("touchend", (event) =>
    {
        const touch = event.changedTouches[0];
        if (touchId === null || touch.identifier !== touchId) return;

        touchId = null;

        const dx = touch.clientX - startX;
        const dy = Math.abs(touch.clientY - startY);
        const distance = direction === "right" ? dx : -dx;

        if (distance < panel.clientWidth * 0.15 || distance < dy * 1.5) return;

        // 在链接上起手时，成功侧滑后要吞掉这次触摸产生的点击。
        if (event.cancelable) event.preventDefault();
        onClose();
    }, { passive: false });

    panel.addEventListener("touchcancel", () =>
    {
        touchId = null;
    }, { passive: true });
}