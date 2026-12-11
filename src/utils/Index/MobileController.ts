export function initMobileController(home: HTMLElement): void
{
    const dialEl = home.querySelector(".selector-dial");
    const entryEl = home.querySelector(".selector-entry");
    const titleEl = dialEl?.querySelector<SVGTextPathElement>("[data-current]");
    const neighborEl = dialEl?.querySelector<SVGTextPathElement>("[data-neighbor]");
    const labelEl = entryEl?.querySelector(".selector-entry-label");
    const descriptionEl = home.querySelector(".selector-description");
    if (
        !(dialEl instanceof SVGSVGElement) ||
        !(entryEl instanceof HTMLAnchorElement) ||
        !titleEl ||
        !neighborEl || 
        !labelEl ||
        !(descriptionEl instanceof HTMLElement)
    )
    {
        return;
    }

    const dial = dialEl;
    const entry = entryEl;
    const title = titleEl;
    const neighbor = neighborEl;
    const label = labelEl;
    const description = descriptionEl

    const dots = Array.from(dial.querySelectorAll<SVGCircleElement>(".selector-dot"));

    const arcEl = dial.querySelector("#mobile-selector-arc");
    if (!(arcEl instanceof SVGPathElement))
    {
        return;
    }

    const arc = arcEl;

    const cx = Number(dial.dataset.centerX);
    const cy = Number(dial.dataset.centerY);
    const radius = Number(dial.dataset.radius);

    const closedAngle = 50;
    const openAngle = 120;

    if (dots.length === 0)
    {
        return;
    }

    let selected = Math.max(0, dots.findIndex(dot => dot.classList.contains("active")));
    let progress = 0;
    let opened = false;
    let frame = 0;

    let pointerId: number | null = null;
    let startX = 0;
    let startY = 0;
    let startProgress = 0;
    let dragDistance = 1;
    let axis: "x" | "y" | null = null;
    let pressedDot = -1;
    let dotTapCancelled = false;

    function setProgress(value: number): void
    {
        progress = Math.max(0, Math.min(1, value));
        home.style.setProperty("--pull-progress", String(progress));

        const angle = closedAngle + (openAngle - closedAngle) * progress;
        const halfAngle = angle * Math.PI / 360;

        const dx = radius * Math.sin(halfAngle);
        const y = cy + radius * Math.cos(halfAngle);

        arc.setAttribute(
            "d",
            `M ${cx - dx} ${y} A ${radius} ${radius} 0 0 0 ${cx + dx} ${y}`,
        );
    }

    function showSection(index: number): void
    {
        selected = (index + dots.length) % dots.length;

        const dot = dots[selected];
        const name = dot.dataset.title ?? "";
        const href = dot.dataset.href;

        dots.forEach((item, i) => item.classList.toggle("active", i === selected));
        title.textContent = name;
        label.textContent = href ? "前往" : "施工中";

        description.textContent = dot.dataset.description ?? "";

        if (opened && href)
        {
            entry.href = href;
            entry.tabIndex = 0;
            entry.setAttribute("aria-label", `前往 ${name}`);
            entry.removeAttribute("aria-hidden");
        }
        else
        {
            entry.removeAttribute("href");
            entry.tabIndex = -1;
            entry.setAttribute("aria-hidden", "true");
        }
    }

    const swipeSnapTimeMs = 300;
    const swipeThreshold = 0.5;

    let swipeProgress = 0;
    let swipeDistance = 1;
    let swipeSettling = false;

    function renderSwipe(value: number, targetIndex?: number): void
    {
        swipeProgress = Math.max(-1, Math.min(1, value));

        const direction = Math.sign(swipeProgress);
        const amount = Math.abs(swipeProgress);
        const next = targetIndex ?? (selected + direction + dots.length) % dots.length;
        const descriptionFadeRange = 0.2;

        // if (descriptionEl instanceof HTMLElement)
        // {
        // 过半时文字已经完全透明，此时换文案。
        const index = amount < 0.5 ? selected : next;
        const desc = dots[index].dataset.description ?? "";

        if (description.textContent !== desc)
        {
            description.textContent = desc;
        }

        // 前 20% 从 1 降到 0，后 20% 从 0 升到 1。
        const edgeDistance = Math.min(amount, 1 - amount);
        const opacity = Math.max(0, 1 - edgeDistance / descriptionFadeRange);

        description.style.setProperty("--description-swipe-opacity", String(opacity));
        // }

        // 当前标题沿弧线离开中央，相邻标题从另一侧进入。
        const offset = 65;
        title.setAttribute("startOffset", `${50 - swipeProgress * offset}%`);
        title.style.opacity = String(1 - amount);

        const nextTitle = direction === 0 ? "" : dots[next].dataset.title ?? "";

        if (neighbor.textContent !== nextTitle)
        {
            neighbor.textContent = nextTitle;
        }

        neighbor.setAttribute("startOffset", `${50 + direction * (1 - amount) * offset}%`);
        neighbor.style.opacity = String(amount);

        // 例如拖了 30%，当前点保留 70% 的亮色，相邻点得到 30%。
        dots.forEach((dot, index) =>
        {
            let light = 0;

            if (index === selected)
            {
                light = 1 - amount;
            }
            else if (index === next)
            {
                light = amount;
            }

            dot.style.setProperty("--dot-light", `${light * 100}%`);
        });
    }

    function settleSwipe(commit: boolean, targetIndex?: number, clickDirection?: number): void
    {
        const from = swipeProgress;
        const direction = clickDirection ?? Math.sign(from);
        const target = commit ? direction : 0;
        const startTime = performance.now();

        function finish(): void
        {
            if (commit && direction !== 0)
            {
                showSection(targetIndex ?? selected + direction);
            }

            renderSwipe(0);
            swipeSettling = false;
        }

        if (from === target)
        {
            finish();
            return;
        }

        swipeSettling = true;

        function animate(now: number): void
        {
            const t = Math.min(1, (now - startTime) / swipeSnapTimeMs);
            const eased = 1 - (1 - t) ** 3;

            renderSwipe(from + (target - from) * eased, targetIndex);

            if (t < 1)
            {
                requestAnimationFrame(animate);
            }
            else
            {
                finish();
            }
        }

        requestAnimationFrame(animate);
    }

    function switchToDot(index: number): void
    {
        if (index === selected || swipeSettling) return;

        const forward = (index - selected + dots.length) % dots.length;
        const backward = dots.length - forward;
        const direction = forward <= backward ? 1 : -1;

        settleSwipe(true, index, direction);
    }

    function snap(open: boolean): void
    {
        opened = open;
        showSection(selected);

        const from = progress;
        const target = open ? 1 : 0;
        const startTime = performance.now();

        function animate(now: number): void
        {
            const t = Math.min(1, (now - startTime) / 220);
            const eased = 1 - (1 - t) ** 3;

            setProgress(from + (target - from) * eased);

            if (t < 1)
            {
                frame = requestAnimationFrame(animate);
            }
        }

        cancelAnimationFrame(frame);
        frame = requestAnimationFrame(animate);
    }

    dial.addEventListener("pointerdown", (event) =>
    {
        if (!event.isPrimary || event.button !== 0 || pointerId !== null || swipeSettling) return;

        cancelAnimationFrame(frame);
        pointerId = event.pointerId;
        startX = event.clientX;
        startY = event.clientY;
        startProgress = progress;
        dragDistance = Math.max(48, home.clientHeight * 0.12);
        swipeDistance = Math.max(1, dial.getBoundingClientRect().width * 0.45);
        axis = null;

        pressedDot = opened && progress === 1
            ? dots.findIndex(dot => dot === event.target)
            : -1;

        dotTapCancelled = false;

        dial.setPointerCapture(event.pointerId);
    });

    function updateDrag(event: PointerEvent): void
    {
        const dx = event.clientX - startX;
        const dy = event.clientY - startY;

        if (pressedDot >= 0)
        {
            if (Math.hypot(dx, dy) >= 6)
            {
                dotTapCancelled = true;
            }

            return;
        }

        if (axis === null)
        {
            if (Math.max(Math.abs(dx), Math.abs(dy)) < 6) return;

            axis = Math.abs(dx) > Math.abs(dy) ? "x" : "y";
        }

        if (axis === "y")
        {
            setProgress(startProgress + dy / dragDistance);
        }
        else if (axis === "x" && opened && progress === 1)
        {
            renderSwipe(-dx / swipeDistance);
        }
    }

    dial.addEventListener("pointermove", (event) =>
    {
        if (event.pointerId === pointerId) updateDrag(event);
    });

    dial.addEventListener("pointerup", (event) =>
    {
        if (event.pointerId !== pointerId) return;

        updateDrag(event);
        pointerId = null;

        if (pressedDot >= 0)
        {
            const index = pressedDot;
            pressedDot = -1;

            if (!dotTapCancelled)
            {
                switchToDot(index);
            }

            return;
        }

        if (axis === "x" && opened && progress === 1)
        {
            settleSwipe(Math.abs(swipeProgress) >= swipeThreshold);
            return;
        }

        snap(axis === "y" ? progress >= 0.5 : opened);
    });

    dial.addEventListener("pointercancel", (event) =>
    {
        if (event.pointerId !== pointerId) return;

        pointerId = null;

        if (axis === "x" && swipeProgress !== 0)
        {
            settleSwipe(false);
            return;
        }

        snap(opened);
    });

    setProgress(0);
    showSection(selected);
    renderSwipe(0);
}
