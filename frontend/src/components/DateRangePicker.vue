<template>
	<div class="dp">
		<button
			ref="trigger"
			type="button"
			class="dp-trigger"
			:class="{ 'dp-trigger-open': open }"
			aria-haspopup="dialog"
			:aria-expanded="open"
			:aria-label="ariaLabel"
			@click="toggle"
			@keydown.down.prevent="openPicker"
		>
			<CalendarDays :size="16" class="shrink-0 text-[#737780]" />
			<span class="truncate" :class="hasValue ? 'font-medium text-[#33353A]' : 'text-[#858891]'">{{ label }}</span>
		</button>
		<button v-if="hasValue" type="button" class="dp-clear" aria-label="Clear dates" @click.stop="clear"><X :size="14" /></button>
		<ChevronDown v-else :size="16" class="dp-chevron" :class="{ 'rotate-180': open }" />

		<Teleport to="body">
			<div v-if="open" ref="panel" class="dp-pop" :style="popStyle" role="dialog" aria-label="Choose dates">
				<!-- Month / year jump -->
				<div v-if="mode === 'months'" class="dp-mview">
					<header class="dp-mhead">
						<button type="button" class="dp-nav" aria-label="Previous year" @click="shiftYear(-1)"><ChevronLeft :size="16" /></button>
						<span class="dp-title dp-title-static">{{ pickerYear }}</span>
						<button type="button" class="dp-nav" aria-label="Next year" @click="shiftYear(1)"><ChevronRight :size="16" /></button>
					</header>
					<div class="dp-mgrid">
						<button v-for="m in monthNames" :key="m.index" type="button" class="dp-month-btn" :class="{ 'dp-month-on': m.index === viewStart.getMonth() && pickerYear === viewStart.getFullYear() }" @click="jumpTo(m.index)">{{ m.label }}</button>
					</div>
				</div>

				<!-- Calendars -->
				<div v-else class="dp-months">
					<section v-for="(m, i) in visibleMonths" :key="m.key" class="dp-month">
						<header class="dp-mhead">
							<button v-if="i === 0" type="button" class="dp-nav" aria-label="Previous month" @click="shiftMonth(-1)"><ChevronLeft :size="16" /></button>
							<span v-else class="dp-nav-gap"></span>
							<button type="button" class="dp-title" aria-label="Choose month and year" @click="openMonths">{{ m.title }}</button>
							<button v-if="i === visibleMonths.length - 1" type="button" class="dp-nav" aria-label="Next month" @click="shiftMonth(1)"><ChevronRight :size="16" /></button>
							<span v-else class="dp-nav-gap"></span>
						</header>
						<div class="dp-dow" aria-hidden="true"><span v-for="d in dow" :key="d">{{ d }}</span></div>
						<div class="dp-grid" @mouseleave="hover = ''">
							<div v-for="cell in m.cells" :key="cell.key" class="dp-cell" :class="cell.cls">
								<button
									v-if="cell.iso"
									type="button"
									class="dp-day"
									:class="{ 'dp-edge': cell.edge, 'dp-today': cell.today && !cell.edge }"
									:aria-label="cell.aria"
									:aria-pressed="cell.edge"
									@click="pick(cell.iso)"
									@mouseenter="hover = cell.iso"
								>{{ cell.day }}</button>
							</div>
						</div>
					</section>
				</div>

				<footer class="dp-foot">
					<span class="dp-summary">{{ summary }}</span>
					<div class="flex items-center gap-2">
						<button type="button" class="dp-btn" @click="goToToday">Today</button>
						<button type="button" class="dp-btn" :disabled="!hasValue && !anchor" @click="clear">Clear</button>
					</div>
				</footer>
			</div>
		</Teleport>
	</div>
</template>

<script setup>
import { CalendarDays, ChevronDown, ChevronLeft, ChevronRight, X } from "lucide-vue-next"
import { computed, nextTick, onBeforeUnmount, ref, watch } from "vue"

const props = defineProps({
	from: { type: String, default: "" },
	to: { type: String, default: "" },
	placeholder: { type: String, default: "Any date" },
	ariaLabel: { type: String, default: "Choose a date range" },
})
const emit = defineEmits(["update:from", "update:to", "change"])

const open = ref(false)
const mode = ref("days") // "days" | "months"
const viewStart = ref(new Date(new Date().getFullYear(), new Date().getMonth(), 1))
const pickerYear = ref(new Date().getFullYear())
const anchor = ref("") // first click of a range that is still being picked
const hover = ref("")
const twoUp = ref(true)
const trigger = ref(null)
const panel = ref(null)
const popStyle = ref({})

// ---- Date helpers (all local time, ISO yyyy-mm-dd) --------------------------
const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`
const parse = (value) => { const [y, m, d] = String(value).split("-").map(Number); return new Date(y, m - 1, d) }
const fmt = (value) => parse(value).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" })
const dow = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
const monthNames = Array.from({ length: 12 }, (_, index) => ({ index, label: new Date(2000, index, 1).toLocaleDateString(undefined, { month: "short" }) }))
const todayIso = () => iso(new Date())

const hasValue = computed(() => Boolean(props.from || props.to))
const label = computed(() => {
	if (props.from && props.to) return `${fmt(props.from)} – ${fmt(props.to)}`
	if (props.from) return `From ${fmt(props.from)}`
	if (props.to) return `Until ${fmt(props.to)}`
	return props.placeholder
})

// The range being drawn: the pending pick while selecting, otherwise the saved value
const shown = computed(() => {
	if (anchor.value) {
		const end = hover.value || anchor.value
		return anchor.value <= end ? [anchor.value, end] : [end, anchor.value]
	}
	return props.from && props.to ? [props.from, props.to] : props.from ? [props.from, props.from] : props.to ? [props.to, props.to] : null
})

function buildMonth(first) {
	const year = first.getFullYear()
	const month = first.getMonth()
	const offset = (first.getDay() + 6) % 7
	const days = new Date(year, month + 1, 0).getDate()
	const today = todayIso()
	const [lo, hi] = shown.value || []
	const cells = Array.from({ length: 42 }, (_, index) => {
		const day = index - offset + 1
		if (day < 1 || day > days) return { key: `${year}-${month}-b${index}`, cls: "" }
		const value = iso(new Date(year, month, day))
		const inRange = Boolean(lo) && value >= lo && value <= hi
		const edge = Boolean(lo) && (value === lo || value === hi)
		return {
			key: value,
			iso: value,
			day,
			edge,
			today: value === today,
			aria: parse(value).toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long", year: "numeric" }),
			cls: [inRange ? "dp-in" : "", Boolean(lo) && value === lo ? "dp-start" : "", Boolean(lo) && value === hi ? "dp-end" : ""].filter(Boolean).join(" "),
		}
	})
	return { key: `${year}-${month}`, title: first.toLocaleDateString(undefined, { month: "long", year: "numeric" }), cells }
}
const visibleMonths = computed(() => {
	const count = twoUp.value ? 2 : 1
	return Array.from({ length: count }, (_, i) => buildMonth(new Date(viewStart.value.getFullYear(), viewStart.value.getMonth() + i, 1)))
})

const summary = computed(() => {
	if (anchor.value) return "Now pick the end date"
	if (props.from && props.to) {
		const days = Math.round((parse(props.to) - parse(props.from)) / 86400000) + 1
		return `${days} day${days === 1 ? "" : "s"} selected`
	}
	return "Pick a start date, then an end date"
})

// ---- Interaction ---------------------------------------------------------------
function pick(value) {
	if (!anchor.value) {
		anchor.value = value
		hover.value = value
		return
	}
	const [from, to] = anchor.value <= value ? [anchor.value, value] : [value, anchor.value]
	anchor.value = ""
	hover.value = ""
	emit("update:from", from)
	emit("update:to", to)
	emit("change", { from, to })
	closePicker()
}
function clear() {
	anchor.value = ""
	hover.value = ""
	emit("update:from", "")
	emit("update:to", "")
	emit("change", { from: "", to: "" })
}
function shiftMonth(step) { viewStart.value = new Date(viewStart.value.getFullYear(), viewStart.value.getMonth() + step, 1) }
function shiftYear(step) { pickerYear.value += step }
function openMonths() { pickerYear.value = viewStart.value.getFullYear(); mode.value = "months" }
function jumpTo(monthIndex) { viewStart.value = new Date(pickerYear.value, monthIndex, 1); mode.value = "days" }
function goToToday() {
	const now = new Date()
	viewStart.value = new Date(now.getFullYear(), now.getMonth(), 1)
	mode.value = "days"
}

// ---- Popover ---------------------------------------------------------------
function place() {
	const el = trigger.value
	if (!el) return
	const rect = el.getBoundingClientRect()
	twoUp.value = window.innerWidth >= 720
	const width = twoUp.value ? 580 : Math.min(320, window.innerWidth - 24)
	const height = 400
	const below = window.innerHeight - rect.bottom - 12
	const above = rect.top - 12
	const openUp = below < height && above > below
	const left = Math.max(12, Math.min(rect.left, window.innerWidth - width - 12))
	const style = { position: "fixed", left: `${left}px`, width: `${width}px`, zIndex: 110 }
	if (openUp) style.bottom = `${window.innerHeight - rect.top + 6}px`
	else style.top = `${rect.bottom + 6}px`
	popStyle.value = style
}
function openPicker() {
	if (open.value) return
	anchor.value = ""
	hover.value = ""
	mode.value = "days"
	const base = props.from ? parse(props.from) : new Date()
	viewStart.value = new Date(base.getFullYear(), base.getMonth(), 1)
	place()
	open.value = true
	nextTick(place)
}
function closePicker() { open.value = false }
function toggle() { open.value ? closePicker() : openPicker() }

function onKeydown(event) {
	if (event.key !== "Escape") return
	event.preventDefault()
	event.stopPropagation()
	if (mode.value === "months") { mode.value = "days"; return }
	closePicker()
	nextTick(() => trigger.value?.focus())
}
function onPointerDown(event) {
	if (trigger.value?.contains(event.target) || panel.value?.contains(event.target)) return
	closePicker()
}
function listen(on) {
	const method = on ? "addEventListener" : "removeEventListener"
	document[method]("mousedown", onPointerDown)
	document[method]("keydown", onKeydown, true)
	window[method]("resize", place)
	window[method]("scroll", place, true)
}
watch(open, (isOpen, wasOpen) => {
	if (isOpen && !wasOpen) listen(true)
	if (!isOpen && wasOpen) listen(false)
})
onBeforeUnmount(() => listen(false))
</script>

<style scoped>
.dp { position: relative; min-width: 260px; }

/* Trigger: same control as the other dropdowns */
.dp-trigger { display: flex; width: 100%; height: 44px; align-items: center; gap: 10px; border: 1px solid #d9dbe0; border-radius: 8px; background: #fff; padding: 0 64px 0 12px; text-align: left; font-size: 14px; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.03); transition: border-color 0.15s, box-shadow 0.15s; }
.dp-trigger:hover { border-color: #bfc2c8; }
.dp-trigger:focus-visible, .dp-trigger-open { border-color: #c8102e; outline: none; box-shadow: 0 0 0 3px rgba(200, 16, 46, 0.1); }
.dp-clear { position: absolute; right: 8px; top: 50%; display: flex; height: 28px; width: 28px; transform: translateY(-50%); align-items: center; justify-content: center; border-radius: 6px; color: #737780; transition: background 0.15s, color 0.15s; }
.dp-clear:hover { background: #f4f5f7; color: #a10e24; }
.dp-chevron { pointer-events: none; position: absolute; right: 14px; top: 50%; margin-top: -8px; color: #737780; transition: transform 0.15s; }

/* Popover */
.dp-pop { overflow: hidden; border: 1px solid #e4e6ea; border-radius: 12px; background: #fff; box-shadow: 0 12px 30px rgba(31, 35, 45, 0.14); }
.dp-months { display: flex; gap: 24px; padding: 16px; }
.dp-month { min-width: 0; flex: 1; }
.dp-mhead { display: flex; align-items: center; justify-content: space-between; gap: 4px; margin-bottom: 8px; }
.dp-nav, .dp-nav-gap { display: flex; height: 32px; width: 32px; flex-shrink: 0; align-items: center; justify-content: center; }
.dp-nav { border-radius: 8px; color: #62656d; transition: background 0.15s, color 0.15s; }
.dp-nav:hover { background: #f4f5f7; color: #a10e24; }
.dp-title { flex: 1; border-radius: 8px; padding: 6px 8px; text-align: center; font-size: 14px; font-weight: 600; color: #25272b; transition: background 0.15s; }
.dp-title:hover { background: #f4f5f7; }
.dp-title-static { cursor: default; }
.dp-title-static:hover { background: transparent; }

.dp-dow { display: grid; grid-template-columns: repeat(7, 1fr); margin-bottom: 4px; text-align: center; font-size: 12px; font-weight: 600; color: #858891; }
.dp-dow span { padding: 4px 0; }
.dp-grid { display: grid; grid-template-columns: repeat(7, 1fr); }
.dp-cell { display: flex; height: 36px; align-items: center; justify-content: center; }
.dp-day { display: flex; height: 34px; width: 34px; align-items: center; justify-content: center; border-radius: 8px; font-size: 13px; font-weight: 500; color: #33353a; font-variant-numeric: tabular-nums; transition: background 0.12s, color 0.12s; }
.dp-day:hover { background: #f4f5f7; }
.dp-today { box-shadow: inset 0 0 0 1px #c8102e; font-weight: 700; color: #a10e24; }
.dp-edge, .dp-edge:hover { background: #c8102e; color: #fff; font-weight: 700; }

/* Range band behind the days */
.dp-in { background: #fce8eb; }
.dp-in .dp-day:hover { background: #f9d9de; }
.dp-start { border-radius: 8px 0 0 8px; }
.dp-end { border-radius: 0 8px 8px 0; }
.dp-start.dp-end { border-radius: 8px; }
.dp-grid > .dp-in:nth-child(7n + 1) { border-top-left-radius: 8px; border-bottom-left-radius: 8px; }
.dp-grid > .dp-in:nth-child(7n) { border-top-right-radius: 8px; border-bottom-right-radius: 8px; }

/* Month / year view */
.dp-mview { padding: 16px; }
.dp-mgrid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; padding-top: 8px; }
.dp-month-btn { height: 48px; border-radius: 8px; font-size: 14px; font-weight: 500; color: #44474e; transition: background 0.12s; }
.dp-month-btn:hover { background: #f4f5f7; }
.dp-month-on { background: #fce8eb; color: #a10e24; font-weight: 700; }

.dp-foot { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; border-top: 1px solid #ecedef; background: #fcfcfd; padding: 10px 16px; }
.dp-summary { font-size: 12px; color: #737780; }
.dp-btn { height: 32px; border: 1px solid #d9dbe0; border-radius: 8px; background: #fff; padding: 0 12px; font-size: 13px; font-weight: 600; color: #33353a; transition: background 0.15s, color 0.15s; }
.dp-btn:hover:not(:disabled) { background: #f7f7f8; color: #a10e24; }
.dp-btn:disabled { opacity: 0.5; cursor: default; }

.dp button:focus-visible, .dp-pop button:focus-visible { outline: 2px solid rgba(200, 16, 46, 0.45); outline-offset: 1px; }
</style>
