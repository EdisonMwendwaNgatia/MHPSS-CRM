<template>
	<div class="af" :class="{ 'af-has-content': chips.length || open }">
		<!-- Applied filters: visible while the panel is collapsed, and always on print -->
		<div v-if="chips.length" v-show="!open" class="af-chips" role="group" aria-label="Applied filters">
			<span class="af-chips-title">Showing</span>
			<span v-for="c in chips" :key="c.id" class="af-chip">
				<span class="af-chip-text"><b>{{ c.label }}:</b> {{ c.text }}</span>
				<button type="button" class="af-chip-x" :aria-label="`Remove ${c.label} filter`" @click="remove(c)"><X :size="12" /></button>
			</span>
			<button type="button" class="af-link" @click="$emit('clear')">Clear all</button>
		</div>

		<!-- Expandable panel -->
		<div class="af-wrap" :class="{ 'af-open': open }">
			<div class="af-inner" :inert="open ? null : ''" :aria-hidden="!open">
				<section class="af-panel" :aria-label="`${schema.title} filters`" @keydown.esc.stop="onEscape">
					<header class="af-head">
						<div class="min-w-0">
							<h2 class="af-title">Filter {{ schema.title.toLowerCase() }}</h2>
							<p class="af-sub">{{ schema.hint }}</p>
						</div>
						<div class="flex shrink-0 items-center gap-2">
							<span v-if="chips.length" class="af-token">{{ chips.length }} applied</span>
							<button type="button" class="af-btn af-btn-sm" @click="$emit('update:open', false)"><ChevronDown :size="14" class="rotate-180" /> Collapse</button>
						</div>
					</header>

					<div class="af-body">
						<!-- Date range -->
						<div class="af-group">
							<div class="af-label">{{ schema.dateLabel }}</div>
							<p v-if="schema.dateHint" class="af-hint">{{ schema.dateHint }}</p>
							<div class="af-date-row">
								<div class="af-seg" role="group" :aria-label="`${schema.dateLabel} presets`">
									<button v-for="p in presets" :key="p.key" type="button" class="af-seg-btn" :class="{ 'af-seg-on': isPreset(p) }" :aria-pressed="isPreset(p)" @click="setPreset(p)">{{ p.label }}</button>
								</div>
								<div class="af-date">
									<span>Custom range</span>
									<DateRangePicker v-model:from="draft.date_from" v-model:to="draft.date_to" />
								</div>
							</div>
						</div>

						<!-- Fields -->
						<p v-if="!hasOptions" class="af-hint mt-5">Loading filter options…</p>
						<div v-else-if="fields.length" class="af-fields">
							<div v-for="f in fields" :key="f.key" class="af-group" :class="{ 'af-wide': kindOf(f) === 'chips' && optionsOf(f).length > 4 }">
								<div class="af-label">{{ f.label }}<span v-if="count(f.key)" class="af-count">{{ count(f.key) }}</span></div>

								<!-- Short lists: toggle chips -->
								<div v-if="kindOf(f) === 'chips'" class="af-opts">
									<button v-for="o in optionsOf(f)" :key="o.value" type="button" class="af-opt" :class="{ 'af-opt-on': has(f.key, o.value) }" :aria-pressed="has(f.key, o.value)" @click="toggle(f.key, o.value)">
										<Check v-if="has(f.key, o.value)" :size="13" />{{ o.label }}
									</button>
								</div>

								<!-- Long lists: searchable multi-select -->
								<button
									v-else
									:ref="(el) => setTrigger(f.key, el)"
									type="button"
									class="af-select"
									:class="{ 'af-select-open': openField === f.key }"
									aria-haspopup="listbox"
									:aria-expanded="openField === f.key"
									:aria-label="f.label"
									@click="toggleField(f.key)"
								>
									<span class="truncate" :class="count(f.key) ? 'font-medium text-[#33353A]' : 'text-[#858891]'">{{ summary(f) }}</span>
									<ChevronDown :size="16" class="shrink-0 text-[#737780] transition-transform" :class="openField === f.key ? 'rotate-180' : ''" />
								</button>
							</div>
						</div>
					</div>

					<footer class="af-foot">
						<div class="flex items-center gap-2">
							<button type="button" class="af-btn af-btn-primary" @click="apply"><Check :size="15" /> Apply filters</button>
							<button type="button" class="af-btn" @click="clearAll">Clear all</button>
						</div>
						<span v-if="dirty" class="af-dirty" role="status"><i></i>Unapplied changes</span>
						<span v-else-if="loading" class="af-dirty" role="status">Updating charts…</span>
					</footer>
				</section>
			</div>
		</div>

		<!-- Multi-select menu (teleported so the collapsing panel never clips it) -->
		<Teleport to="body">
			<div v-if="activeField" ref="menu" class="af-menu" :style="menuStyle" role="listbox" :aria-label="activeField.label" aria-multiselectable="true">
				<div class="af-menu-search">
					<span class="af-search"><Search :size="15" class="shrink-0 text-[#858891]" /><input ref="searchInput" v-model="search[activeField.key]" type="text" :placeholder="`Search ${activeField.label.toLowerCase()}`" autocomplete="off" /></span>
				</div>
				<ul class="af-options">
					<li v-for="o in visibleOptions(activeField)" :key="o.value" role="option" :aria-selected="has(activeField.key, o.value)">
						<button type="button" class="af-row" :class="{ 'af-row-on': has(activeField.key, o.value) }" @click="toggle(activeField.key, o.value)">
							<span class="af-box"><Check v-if="has(activeField.key, o.value)" :size="11" /></span>
							<span class="truncate">{{ o.label }}</span>
						</button>
					</li>
					<li v-if="!visibleOptions(activeField).length" class="af-none">Nothing matches “{{ search[activeField.key] }}”</li>
				</ul>
				<div class="af-menu-foot">
					<button type="button" class="af-link" :disabled="!count(activeField.key)" :class="{ 'af-link-off': !count(activeField.key) }" @click="draft[activeField.key] = []">Clear selection</button>
					<button type="button" class="af-btn af-btn-sm" @click="openField = null">Done</button>
				</div>
			</div>
		</Teleport>
	</div>
</template>

<script setup>
import { Check, ChevronDown, Search, X } from "lucide-vue-next"
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from "vue"
import DateRangePicker from "./DateRangePicker.vue"

const props = defineProps({
	tab: { type: String, default: "overview" },
	options: { type: Object, default: () => ({}) },
	modelValue: { type: Object, default: () => ({}) },
	open: { type: Boolean, default: false },
	loading: { type: Boolean, default: false },
	scope: { type: String, default: "" },
})
const emit = defineEmits(["update:open", "apply", "clear"])

// ---- What each tab can be filtered by -------------------------------------
// kind: "chips" (toggle buttons), "select" (searchable list). Omit it and short lists (6 or fewer) become chips.
const SCHEMA = {
	overview: {
		title: "Overview",
		hint: "Narrow the programme-wide figures. Each tab keeps its own filters.",
		dateLabel: "Activity period",
		dateHint: "Applies to sessions and baselines. Registered clients are not date-filtered.",
		fields: [
			{ key: "cohort", label: "Cohort", kind: "chips" },
			{ key: "gender", label: "Gender" },
			{ key: "institution", label: "Institution" },
			{ key: "programme_stream", label: "Programme stream", fullScopeOnly: true },
			{ key: "counsellor", label: "Assigned counsellor" },
		],
	},
	clients: {
		title: "Clients",
		hint: "Narrow the client profile charts.",
		dateLabel: "Registration date",
		fields: [
			{ key: "cohort", label: "Cohort", kind: "chips" },
			{ key: "gender", label: "Gender" },
			{ key: "age_band", label: "Age band", kind: "chips" },
			{ key: "case_status", label: "Case status", kind: "chips" },
			{ key: "assignment", label: "Counsellor assignment", kind: "chips" },
			{ key: "disability_status", label: "Disability" },
			{ key: "refugee_status", label: "Refugee status" },
			{ key: "institution", label: "Institution" },
			{ key: "institution_county", label: "Institution county" },
			{ key: "county_location", label: "Client county" },
			{ key: "referral_source", label: "Referral source" },
			{ key: "counsellor", label: "Assigned counsellor" },
			{ key: "programme_stream", label: "Programme stream", fullScopeOnly: true },
		],
	},
	baseline: {
		title: "Baseline",
		hint: "Narrow the verified baseline responses.",
		dateLabel: "Baseline submitted",
		dateHint: "The latest verified baseline within this period is used for each client.",
		fields: [
			{ key: "cohort", label: "Cohort", kind: "chips" },
			{ key: "gender", label: "Gender" },
			{ key: "age_band", label: "Age band", kind: "chips" },
			{ key: "cycle", label: "Baseline cycle", kind: "chips" },
			{ key: "wellbeing_self_rating", label: "Wellbeing rating", kind: "chips" },
			{ key: "stress_frequency", label: "Stress frequency", kind: "chips" },
			{ key: "institution", label: "Institution" },
			{ key: "course_programme", label: "Programme" },
			{ key: "year_of_study", label: "Year of study" },
			{ key: "counsellor", label: "Assigned counsellor" },
		],
	},
	sessions: {
		title: "Sessions",
		hint: "Narrow the completed session records.",
		dateLabel: "Session date",
		fields: [
			{ key: "mode", label: "Mode", kind: "chips" },
			{ key: "urgency_level", label: "Urgency", kind: "chips" },
			{ key: "needs_follow_up", label: "Follow-up needed", kind: "chips" },
			{ key: "session_type", label: "Session type", kind: "chips" },
			{ key: "cohort", label: "Cohort", kind: "chips" },
			{ key: "gender", label: "Gender" },
			{ key: "counsellor", label: "Counsellor" },
			{ key: "institution", label: "Institution" },
		],
	},
}
const schema = computed(() => SCHEMA[props.tab] || SCHEMA.overview)
const hasOptions = computed(() => Object.keys(props.options || {}).length > 0)
const optionsOf = (f) => props.options?.[f.key] || []
const kindOf = (f) => f.kind || (optionsOf(f).length <= 6 ? "chips" : "select")
// Hide fields that have nothing to choose from (e.g. no county data yet) and stream filters for locked scopes.
const fields = computed(() => schema.value.fields.filter((f) => optionsOf(f).length && !(f.fullScopeOnly && props.scope === "WoC")))

// ---- Draft state: nothing is fetched until Apply ---------------------------
const clean = (src) => {
	const out = {}
	for (const [key, value] of Object.entries(src || {})) {
		if (key.startsWith("date_")) { if (value) out[key] = value }
		else if (Array.isArray(value) && value.length) out[key] = [...value]
	}
	return out
}
const signature = (src) => JSON.stringify(Object.keys(src).sort().map((k) => [k, Array.isArray(src[k]) ? [...src[k]].sort() : src[k]]))

const draft = reactive({})
const search = reactive({})
const openField = ref(null)

function reset() {
	for (const key of Object.keys(draft)) delete draft[key]
	Object.assign(draft, clean(props.modelValue))
	for (const key of Object.keys(search)) delete search[key]
	openField.value = null
}
watch([() => props.tab, () => props.modelValue], reset, { immediate: true, deep: true })
watch(() => props.open, (isOpen) => { if (!isOpen) openField.value = null })

const dirty = computed(() => signature(clean(draft)) !== signature(clean(props.modelValue)))

const has = (key, value) => Array.isArray(draft[key]) && draft[key].includes(value)
const count = (key) => (Array.isArray(draft[key]) ? draft[key].length : 0)
function toggle(key, value) {
	const current = Array.isArray(draft[key]) ? [...draft[key]] : []
	const at = current.indexOf(value)
	if (at >= 0) current.splice(at, 1)
	else current.push(value)
	draft[key] = current
}
function onEscape() { if (openField.value) openField.value = null; else emit("update:open", false) }

const labelOf = (key, value) => (props.options?.[key] || []).find((o) => o.value === value)?.label || value
const summarise = (key, values) => {
	const labels = values.map((v) => labelOf(key, v))
	return labels.length <= 2 ? labels.join(", ") : `${labels.slice(0, 2).join(", ")} +${labels.length - 2}`
}
const summary = (f) => {
	const n = count(f.key)
	if (!n) return "Any"
	return n <= 2 ? summarise(f.key, draft[f.key]) : `${n} selected`
}
const visibleOptions = (f) => {
	const q = (search[f.key] || "").trim().toLowerCase()
	return optionsOf(f).filter((o) => !q || o.label.toLowerCase().includes(q))
}

// ---- Multi-select menu -----------------------------------------------------
const triggers = {}
const menu = ref(null)
const searchInput = ref(null)
const menuStyle = ref({})
const activeField = computed(() => fields.value.find((f) => f.key === openField.value) || null)
const setTrigger = (key, el) => { if (el) triggers[key] = el; else delete triggers[key] }

function placeMenu() {
	const el = triggers[openField.value]
	if (!el) return
	const rect = el.getBoundingClientRect()
	const below = window.innerHeight - rect.bottom - 12
	const above = rect.top - 12
	const openUp = below < 300 && above > below
	const style = { position: "fixed", left: `${rect.left}px`, width: `${Math.max(rect.width, 240)}px`, maxHeight: `${Math.max(200, Math.min(380, openUp ? above : below))}px`, zIndex: 110 }
	if (openUp) style.bottom = `${window.innerHeight - rect.top + 6}px`
	else style.top = `${rect.bottom + 6}px`
	menuStyle.value = style
}
function toggleField(key) {
	openField.value = openField.value === key ? null : key
}
function onMenuKey(event) {
	if (event.key !== "Escape") return
	event.preventDefault()
	event.stopPropagation()
	const key = openField.value
	openField.value = null
	nextTick(() => triggers[key]?.focus())
}
function onPointerDown(event) {
	const trigger = triggers[openField.value]
	if (trigger?.contains(event.target) || menu.value?.contains(event.target)) return
	openField.value = null
}
function listen(on) {
	const method = on ? "addEventListener" : "removeEventListener"
	document[method]("mousedown", onPointerDown)
	document[method]("keydown", onMenuKey, true)
	window[method]("resize", placeMenu)
	window[method]("scroll", placeMenu, true)
}
watch(openField, (key, previous) => {
	if (key && !previous) listen(true)
	if (!key && previous) listen(false)
	if (key) {
		placeMenu()
		nextTick(() => { placeMenu(); searchInput.value?.focus() })
	}
})
onBeforeUnmount(() => listen(false))

// ---- Dates -----------------------------------------------------------------
const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`
const daysAgo = (n) => { const d = new Date(); d.setDate(d.getDate() - n); return d }
const presets = [
	{ key: "7d", label: "Last 7 days", range: () => [daysAgo(6), new Date()] },
	{ key: "30d", label: "Last 30 days", range: () => [daysAgo(29), new Date()] },
	{ key: "month", label: "This month", range: () => { const n = new Date(); return [new Date(n.getFullYear(), n.getMonth(), 1), n] } },
	{ key: "quarter", label: "This quarter", range: () => { const n = new Date(); return [new Date(n.getFullYear(), Math.floor(n.getMonth() / 3) * 3, 1), n] } },
	{ key: "year", label: "This year", range: () => { const n = new Date(); return [new Date(n.getFullYear(), 0, 1), n] } },
	{ key: "all", label: "All time", range: null },
]
function setPreset(p) {
	if (!p.range) { delete draft.date_from; delete draft.date_to; return }
	const [from, to] = p.range()
	draft.date_from = iso(from)
	draft.date_to = iso(to)
}
function isPreset(p) {
	if (!p.range) return !draft.date_from && !draft.date_to
	const [from, to] = p.range()
	return draft.date_from === iso(from) && draft.date_to === iso(to)
}
const shortDate = (value) => {
	const [y, m, d] = String(value).split("-").map(Number)
	return new Date(y, m - 1, d).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" })
}

// ---- Applied-filter chips --------------------------------------------------
const chips = computed(() => {
	const applied = clean(props.modelValue)
	const out = []
	if (applied.date_from || applied.date_to) {
		const text = applied.date_from && applied.date_to ? `${shortDate(applied.date_from)} – ${shortDate(applied.date_to)}` : applied.date_from ? `From ${shortDate(applied.date_from)}` : `Until ${shortDate(applied.date_to)}`
		out.push({ id: "date", key: "date", label: schema.value.dateLabel, text })
	}
	for (const f of schema.value.fields) {
		if (applied[f.key]) out.push({ id: f.key, key: f.key, label: f.label, text: summarise(f.key, applied[f.key]) })
	}
	return out
})
function remove(chip) {
	const next = clean(props.modelValue)
	if (chip.key === "date") { delete next.date_from; delete next.date_to }
	else delete next[chip.key]
	emit("apply", next)
}

// ---- Actions ---------------------------------------------------------------
function apply() {
	const next = clean(draft)
	if (next.date_from && next.date_to && next.date_from > next.date_to) [next.date_from, next.date_to] = [next.date_to, next.date_from]
	emit("apply", next)
	emit("update:open", false)
}
function clearAll() {
	for (const key of Object.keys(draft)) delete draft[key]
	emit("clear")
}
</script>

<style scoped>
/* Same building blocks as the rest of the app: 12px cards, 8px controls, flat fills, semibold labels */
.af-has-content { margin-top: 16px; }

/* ---- Applied chips ---- */
.af-chips { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.af-chips-title { margin-right: 2px; font-size: 12px; font-weight: 600; color: #737780; }
.af-chip { display: inline-flex; max-width: 100%; align-items: center; gap: 4px; border-radius: 999px; background: #fce8eb; padding: 4px 6px 4px 12px; font-size: 12px; color: #a10e24; }
.af-chip-text { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.af-chip-text b { font-weight: 600; }
.af-chip-x { display: flex; height: 20px; width: 20px; flex-shrink: 0; align-items: center; justify-content: center; border-radius: 999px; color: #a10e24; transition: background 0.15s; }
.af-chip-x:hover { background: rgba(200, 16, 46, 0.14); }
.af-link { font-size: 12px; font-weight: 600; color: #a10e24; }
.af-link:hover:not(:disabled) { text-decoration: underline; }
.af-link-off { color: #b8bbc1; cursor: default; }

/* ---- Smooth expand / collapse without measuring heights ---- */
.af-wrap { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.3s cubic-bezier(0.22, 1, 0.36, 1), margin-top 0.3s cubic-bezier(0.22, 1, 0.36, 1); }
.af-open { grid-template-rows: 1fr; margin-top: 12px; }
.af-inner { min-height: 0; overflow: hidden; padding: 3px; margin: -3px; }

/* ---- Panel ---- */
.af-panel { overflow: hidden; border: 1px solid #e4e6ea; border-radius: 12px; background: #fff; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.03); }
.af-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; border-bottom: 1px solid #ecedef; padding: 16px 20px; }
.af-title { font-size: 16px; font-weight: 600; line-height: 24px; color: #25272b; }
.af-sub { margin-top: 2px; font-size: 12px; color: #858891; }
.af-token { border-radius: 999px; background: #f4f5f7; padding: 4px 10px; font-size: 12px; font-weight: 600; color: #62656d; }
.af-body { padding: 20px; }

.af-group { min-width: 0; }
.af-label { display: flex; align-items: center; gap: 6px; margin-bottom: 8px; font-size: 12px; font-weight: 600; color: #555860; }
.af-count { display: inline-flex; min-width: 18px; height: 18px; align-items: center; justify-content: center; border-radius: 999px; background: #fce8eb; padding: 0 5px; font-size: 11px; font-weight: 700; color: #a10e24; }
.af-hint { margin: -4px 0 10px; font-size: 12px; color: #858891; }

.af-fields { display: grid; gap: 20px 24px; margin-top: 20px; border-top: 1px solid #ecedef; padding-top: 20px; grid-template-columns: repeat(1, minmax(0, 1fr)); }
@media (min-width: 768px) { .af-fields { grid-template-columns: repeat(2, minmax(0, 1fr)); } .af-wide { grid-column: 1 / -1; } }
@media (min-width: 1280px) { .af-fields { grid-template-columns: repeat(3, minmax(0, 1fr)); } .af-wide { grid-column: span 2; } }

/* ---- Date presets: grey track with a white selected button, like the other toggles ---- */
.af-date-row { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 12px 20px; }
.af-seg { display: flex; flex-wrap: wrap; gap: 4px; border-radius: 12px; background: #f4f5f7; padding: 4px; }
.af-seg-btn { height: 36px; border-radius: 8px; padding: 0 12px; font-size: 13px; font-weight: 600; color: #62656d; white-space: nowrap; transition: background 0.15s, color 0.15s; }
.af-seg-btn:hover { color: #33353a; }
.af-seg-on { background: #fff; color: #a10e24; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.08), 0 0 0 1px #e4e6ea; }

.af-date { display: flex; flex-direction: column; gap: 4px; font-size: 12px; font-weight: 600; color: #737780; }

/* ---- Toggle chips ---- */
.af-opts { display: flex; flex-wrap: wrap; gap: 8px; }
.af-opt { display: inline-flex; min-height: 36px; align-items: center; gap: 6px; border: 1px solid #d9dbe0; border-radius: 8px; background: #fff; padding: 0 12px; font-size: 13px; font-weight: 500; color: #44474e; transition: background 0.15s, border-color 0.15s, color 0.15s; }
.af-opt:hover { border-color: #bfc2c8; background: #f7f7f8; }
.af-opt-on, .af-opt-on:hover { border-color: #c8102e; background: #fce8eb; font-weight: 600; color: #a10e24; }

/* ---- Multi-select trigger (matches the counsellor picker) ---- */
.af-select { display: flex; width: 100%; height: 44px; align-items: center; justify-content: space-between; gap: 12px; border: 1px solid #d9dbe0; border-radius: 8px; background: #fff; padding: 0 14px; text-align: left; font-size: 14px; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.03); transition: border-color 0.15s, box-shadow 0.15s; }
.af-select:hover { border-color: #bfc2c8; }
.af-select-open, .af-select:focus-visible { border-color: #c8102e; outline: none; box-shadow: 0 0 0 3px rgba(200, 16, 46, 0.1); }

/* ---- Multi-select menu ---- */
.af-menu { display: flex; flex-direction: column; overflow: hidden; border: 1px solid #e4e6ea; border-radius: 12px; background: #fff; box-shadow: 0 12px 30px rgba(31, 35, 45, 0.14); }
.af-menu-search { flex-shrink: 0; border-bottom: 1px solid #ecedef; padding: 8px; }
.af-search { display: flex; height: 36px; align-items: center; gap: 8px; border-radius: 8px; background: #f4f5f7; padding: 0 12px; }
.af-search input { min-width: 0; flex: 1; border: 0; background: transparent; padding: 0; font-size: 14px; color: #33353a; outline: none; box-shadow: none; }
.af-search input::placeholder { color: #a0a2a8; }
.af-options { min-height: 0; flex: 1; overflow-y: auto; padding: 6px; }
.af-row { display: flex; width: 100%; align-items: center; gap: 10px; border-radius: 8px; padding: 9px 10px; text-align: left; font-size: 14px; color: #44474e; transition: background 0.12s; }
.af-row:hover { background: #f7f7f8; }
.af-row-on { background: #fce8eb; color: #a10e24; font-weight: 600; }
.af-row-on:hover { background: #f9d9de; }
.af-box { display: flex; height: 16px; width: 16px; flex-shrink: 0; align-items: center; justify-content: center; border: 1px solid #c9ccd2; border-radius: 4px; background: #fff; color: #fff; }
.af-row-on .af-box { border-color: #c8102e; background: #c8102e; }
.af-none { padding: 18px 12px; text-align: center; font-size: 13px; color: #858891; }
.af-menu-foot { display: flex; flex-shrink: 0; align-items: center; justify-content: space-between; gap: 12px; border-top: 1px solid #ecedef; background: #fcfcfd; padding: 8px 12px; }

/* ---- Footer + buttons ---- */
.af-foot { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; border-top: 1px solid #ecedef; background: #fcfcfd; padding: 14px 20px; }
.af-btn { display: inline-flex; min-height: 42px; align-items: center; justify-content: center; gap: 6px; border: 1px solid #d9dbe0; border-radius: 10px; background: #fff; padding: 0 16px; font-size: 14px; font-weight: 600; color: #33353a; transition: background 0.15s, border-color 0.15s, color 0.15s; }
.af-btn:hover { background: #f7f7f8; }
.af-btn-sm { min-height: 36px; border-radius: 8px; padding: 0 12px; font-size: 13px; }
.af-btn-primary { border-color: #c8102e; background: #c8102e; color: #fff; }
.af-btn-primary:hover { border-color: #a10e24; background: #a10e24; }
.af-dirty { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 500; color: #737780; }
.af-dirty i { height: 7px; width: 7px; border-radius: 999px; background: #c9a227; }

.af button:focus-visible, .af-menu button:focus-visible { outline: 2px solid rgba(200, 16, 46, 0.45); outline-offset: 2px; }

@media (prefers-reduced-motion: reduce) { .af-wrap { transition: none; } }
@media print {
	.af-wrap, .af-chip-x, .af-link { display: none !important; }
	.af-chips { display: flex !important; }
}
</style>
