<template>
	<div class="fixed inset-0 z-[100] flex items-center justify-center bg-[#1F232D]/40 p-3 backdrop-blur-[2px] sm:p-5" @click.self="$emit('close')">
		<section class="flex max-h-[94vh] w-full max-w-4xl flex-col overflow-hidden rounded-2xl border border-[#E4E6EA] bg-white shadow-[0_24px_60px_rgba(31,35,45,0.25)] sm:rounded-[28px]" role="dialog" aria-modal="true" aria-labelledby="export-title">
			<header class="flex items-start justify-between gap-4 border-b border-[#ECEDEF] px-5 py-4">
				<div>
					<h2 id="export-title" class="text-base font-semibold text-[#25272B]">Export Excel workbook</h2>
					<p class="mt-0.5 text-xs text-[#858891]">Choose records, filters, and fields. Charts are not included.</p>
				</div>
				<button type="button" class="rounded-lg p-1.5 text-[#858891] transition hover:bg-[#F4F5F7] hover:text-[#33353A]" aria-label="Close" @click="$emit('close')"><X :size="18" /></button>
			</header>

			<div class="min-h-0 flex-1 space-y-5 overflow-y-auto px-5 py-5">
				<ErrorMessage :message="options.error || preview.error" />

				<!-- Dataset switcher + live count -->
				<div class="grid gap-3 sm:grid-cols-[1fr_auto] sm:items-end">
					<div>
						<span class="export-label">Data to export</span>
						<div class="seg-wrap" role="tablist" aria-label="Data to export">
							<button v-for="(dataset, key) in datasets" :key="key" type="button" role="tab" :aria-selected="dataType === key" class="seg" :class="dataType === key ? 'seg-on' : ''" @click="dataType = key">{{ dataset.label }}</button>
						</div>
					</div>
					<div class="count-tile sm:min-w-[220px]">
						<div class="flex items-center gap-2">
							<strong class="text-[28px] font-semibold leading-none tabular-nums text-[#25272B]">{{ preview.data?.count ?? "—" }}</strong>
							<LoaderCircle v-if="preview.loading" :size="16" class="animate-spin text-[#858891]" />
						</div>
						<span class="mt-1.5 block text-xs text-[#858891]">matching records</span>
						<p v-if="preview.data?.truncated" class="mt-1.5 text-xs text-[#A10E24]">Exports are limited to {{ preview.data.limit.toLocaleString() }} records. Add filters to narrow the results.</p>
					</div>
				</div>

				<!-- Filters -->
				<section class="panel">
					<h3 class="panel-title">Filters</h3>
					<div v-if="dataType === 'clients'" class="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
						<div><span class="export-label">Cohort</span><ExportSelect v-model="filters.cohort" :options="cohortOptions" aria-label="Cohort" /></div>
						<div><span class="export-label">Case status</span><ExportSelect v-model="filters.case_status" :options="caseStatusOptions" aria-label="Case status" /></div>
						<div><span class="export-label">Counsellor</span><ExportSelect v-model="filters.assigned_counsellor" :options="counsellorOptions" aria-label="Counsellor" /></div>
						<div><span class="export-label">Programme stream</span><ExportSelect v-model="filters.programme_stream" :options="streamOptions" aria-label="Programme stream" /></div>
						<label class="block"><span class="export-label">Institution</span><input v-model="filters.institution" class="export-field" placeholder="Exact institution name" /></label>
						<label class="block"><span class="export-label">Search</span><input v-model="filters.search" class="export-field" placeholder="Name, code, phone, institution" /></label>
					</div>
					<div v-else-if="dataType === 'counsellors'" class="mt-3 grid gap-3 sm:grid-cols-2">
						<div><span class="export-label">Account status</span><ExportSelect v-model="filters.enabled" :options="enabledOptions" aria-label="Account status" /></div>
						<label class="block"><span class="export-label">Search</span><input v-model="filters.search" class="export-field" placeholder="Name, email, user ID" /></label>
					</div>
					<div v-else class="mt-3 space-y-4">
						<div class="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
							<div><span class="export-label">{{ dataType === 'sessions' ? 'Session status' : 'Baseline status' }}</span><ExportSelect v-model="filters.status" :options="statusOptions" :aria-label="dataType === 'sessions' ? 'Session status' : 'Baseline status'" /></div>
							<div v-if="dataType === 'sessions'"><span class="export-label">Session type</span><ExportSelect v-model="filters.session_type" :options="sessionTypeOptions" aria-label="Session type" /></div>
							<div v-if="dataType === 'sessions'"><span class="export-label">Counsellor</span><ExportSelect v-model="filters.counsellor_id" :options="counsellorOptions" aria-label="Counsellor" /></div>
							<div v-if="dataType === 'baselines'"><span class="export-label">Cycle</span><ExportSelect v-model="filters.cycle" :options="cycleOptions" aria-label="Cycle" /></div>
							<div v-if="dataType === 'baselines'"><span class="export-label">Review status</span><ExportSelect v-model="filters.review_status" :options="reviewOptions" aria-label="Review status" /></div>
							<label class="block"><span class="export-label">From</span><input v-model="filters.date_from" type="date" class="export-field" /></label>
							<label class="block"><span class="export-label">To</span><input v-model="filters.date_to" type="date" class="export-field" /></label>
						</div>
						<div>
							<label class="export-label" for="export-client-search">Specific clients <span class="font-normal text-[#858891]">(leave empty for all matching clients)</span></label>
							<input id="export-client-search" v-model="clientSearch" class="export-field" placeholder="Search by client name, code, or ID" />
							<div v-if="clientOptions.data?.length" class="mt-2 max-h-40 overflow-y-auto rounded-2xl border border-[#E4E6EA] bg-white p-1.5">
								<label v-for="client in clientOptions.data" :key="client.name" class="row-hover flex cursor-pointer items-center gap-3 rounded-lg px-3 py-2 text-sm">
									<input type="checkbox" class="export-check" :checked="filters.client_ids.includes(client.name)" @change="toggleClient(client.name)" />
									<span class="min-w-0 flex-1 truncate font-medium text-[#33353A]">{{ client.full_name || client.name }} <span class="text-xs font-normal text-[#858891]">{{ client.scholar_code || client.name }}</span></span>
								</label>
							</div>
							<div v-if="filters.client_ids.length" class="mt-2 flex flex-wrap gap-1.5"><button v-for="id in filters.client_ids" :key="id" type="button" class="token token-removable" @click="toggleClient(id)">{{ clientLabels[id] || id }} ×</button></div>
						</div>
					</div>
				</section>

				<!-- Fields -->
				<section class="panel">
					<div class="flex flex-wrap items-center justify-between gap-3">
						<div><h3 class="panel-title">Fields to include</h3><p class="mt-0.5 text-xs text-[#858891]">Timestamps such as Created On and Modified are selectable fields.</p></div>
						<div class="flex gap-2">
							<button type="button" class="tool-btn" @click="selectedFields = visibleFields.map((field) => field.field)">Select shown</button>
							<button type="button" class="tool-btn" @click="selectedFields = []">Clear</button>
						</div>
					</div>
					<input v-model="fieldSearch" class="export-field mt-3" placeholder="Find a field" aria-label="Find a field" />
					<div class="mt-3 grid max-h-56 gap-1 overflow-y-auto rounded-2xl border border-[#ECEDEF] bg-[#FCFCFD] p-2 sm:grid-cols-2 lg:grid-cols-3">
						<label v-for="field in visibleFields" :key="field.field" class="row-hover flex min-w-0 cursor-pointer items-center gap-2.5 rounded-lg px-2.5 py-2 text-xs text-[#33353A]">
							<input v-model="selectedFields" type="checkbox" class="export-check" :value="field.field" />
							<span class="truncate" :title="field.label">{{ field.label }}</span>
							<span v-if="['Date', 'Datetime', 'Time'].includes(field.fieldtype)" class="shrink-0 rounded-full bg-[#F4F5F7] px-1.5 py-0.5 text-[10px] font-medium text-[#858891]">time</span>
						</label>
					</div>
					<p class="mt-3"><span class="token">{{ selectedFields.length }} field{{ selectedFields.length === 1 ? '' : 's' }} selected</span></p>
				</section>
			</div>

			<footer class="flex flex-col-reverse gap-3 border-t border-[#ECEDEF] bg-[#FCFCFD] px-5 py-3.5 sm:flex-row sm:items-center sm:justify-between">
				<p class="text-xs text-[#858891]">Exports are limited to {{ preview.data?.limit?.toLocaleString?.() || '25,000' }} rows per workbook.</p>
				<div class="flex justify-end gap-2"><button type="button" class="secondary" @click="$emit('close')">Cancel</button><button type="button" class="primary" :disabled="!selectedFields.length || !preview.data?.count || preview.data?.truncated" @click="download"><Download :size="16" class="mr-2" /> Download Excel</button></div>
			</footer>
		</section>
	</div>
</template>

<script setup>
import { createResource } from "frappe-ui"
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue"
import { Download, LoaderCircle, X } from "lucide-vue-next"
import ExportSelect from "./ExportSelect.vue"

defineEmits(["close"])

const options = createResource({ url: "krcti_mhpss.api.oversight.programme_export_options", auto: true })
const preview = createResource({ url: "krcti_mhpss.api.oversight.programme_export_preview" })
const clientOptions = createResource({ url: "krcti_mhpss.api.oversight.programme_export_client_options" })
const dataType = ref("clients")
const selectedFields = ref([])
const filters = reactive({ cohort: "", case_status: "", assigned_counsellor: "", programme_stream: "", institution: "", search: "", enabled: "", status: "", session_type: "", counsellor_id: "", cycle: "", review_status: "", date_from: "", date_to: "", client_ids: [] })
const clientSearch = ref("")
const clientLabels = reactive({})
const fieldSearch = ref("")
let previewTimer
let clientTimer

const optionData = computed(() => options.data || {})
const datasets = computed(() => optionData.value.datasets || {})
const fields = computed(() => datasets.value[dataType.value]?.fields || [])
const visibleFields = computed(() => {
	const query = fieldSearch.value.trim().toLowerCase()
	return fields.value.filter((field) => !query || field.label.toLowerCase().includes(query) || field.field.toLowerCase().includes(query))
})
const exportFilters = computed(() => {
	const result = {}
	for (const [key, value] of Object.entries(filters)) {
		if (key === "client_ids") {
			if (value.length) result.client_ids = value
		} else if (value !== "") result[key] = value
	}
	return result
})

// ---- Dropdown options (first entry is always the "All ..." choice) ----
const withAll = (allLabel, items = [], format = (item) => item) => [{ value: "", label: allLabel }, ...items.map((item) => ({ value: item, label: format(item) }))]
const cohortOptions = computed(() => withAll("All cohorts", optionData.value.cohorts, (cohort) => `Cohort ${cohort}`))
const caseStatusOptions = computed(() => withAll("All statuses", optionData.value.case_statuses))
const streamOptions = computed(() => withAll("All streams", optionData.value.programme_streams))
const counsellorOptions = computed(() => [{ value: "", label: "All counsellors" }, ...(optionData.value.counsellors || []).map((person) => ({ value: person.value, label: person.label }))])
const enabledOptions = [{ value: "", label: "All counsellors" }, { value: "1", label: "Enabled" }, { value: "0", label: "Disabled" }]
const statusOptions = computed(() => withAll("All statuses", dataType.value === "sessions" ? optionData.value.session_statuses : optionData.value.baseline_statuses))
const sessionTypeOptions = computed(() => withAll("All types", optionData.value.session_types))
const cycleOptions = computed(() => withAll("All cycles", optionData.value.baseline_cycles))
const reviewOptions = computed(() => withAll("All review statuses", optionData.value.baseline_review_statuses))

function refreshPreview() {
	clearTimeout(previewTimer)
	previewTimer = setTimeout(() => preview.submit({ data_type: dataType.value, filters: JSON.stringify(exportFilters.value) }), 250)
}

function toggleClient(id) {
	const selected = new Set(filters.client_ids)
	if (selected.has(id)) selected.delete(id)
	else selected.add(id)
	filters.client_ids = [...selected]
}

function download() {
	const params = new URLSearchParams({ data_type: dataType.value, filters: JSON.stringify(exportFilters.value), fields: JSON.stringify(selectedFields.value) })
	window.location.assign(`/api/method/krcti_mhpss.api.oversight.export_programme_data?${params.toString()}`)
}

watch(dataType, (type) => {
	Object.assign(filters, { cohort: "", case_status: "", assigned_counsellor: "", programme_stream: "", institution: "", search: "", enabled: "", status: "", session_type: "", counsellor_id: "", cycle: "", review_status: "", date_from: "", date_to: "", client_ids: [] })
	selectedFields.value = [...(datasets.value[type]?.defaults || [])]
	refreshPreview()
})
watch(filters, refreshPreview, { deep: true })
watch(clientSearch, (search) => {
	clearTimeout(clientTimer)
	clientTimer = setTimeout(() => clientOptions.submit({ search }), 250)
})
watch(() => clientOptions.data, (rows) => {
	for (const row of rows || []) clientLabels[row.name] = row.full_name || row.name
})
watch(() => options.data, (data) => {
	selectedFields.value = [...(data?.datasets?.[dataType.value]?.defaults || [])]
	refreshPreview()
})

onMounted(() => {
	clientOptions.submit({ search: "" })
})
onBeforeUnmount(() => {
	clearTimeout(previewTimer)
	clearTimeout(clientTimer)
})
</script>

<style scoped>
/* Match the rounded surfaces used throughout Programme Analytics. */
.panel { border: 1px solid #e4e6ea; border-radius: 24px; background: #fff; padding: 16px; }
.panel-title { font-size: 14px; font-weight: 600; color: #25272b; }
.count-tile { display: flex; flex-direction: column; justify-content: center; border: 1px solid #ecedef; border-radius: 20px; background: #fafafb; padding: 12px 16px; }

.seg-wrap { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; gap: 8px; border-radius: 12px; background: #f4f5f7; padding: 4px; }
.seg { height: 40px; border-radius: 8px; padding: 0 16px; font-size: 14px; font-weight: 600; color: #62656d; white-space: nowrap; transition: background 0.15s, color 0.15s; }
.seg:hover { color: #33353a; }
.seg-on { background: #fff; color: #a10e24; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.08), 0 0 0 1px #e4e6ea; }
.seg:focus-visible, .primary:focus-visible, .secondary:focus-visible, .tool-btn:focus-visible { outline: 2px solid rgba(200, 16, 46, 0.45); outline-offset: 2px; }
@media (max-width: 639px) { .seg-wrap { grid-auto-flow: row; } }

.export-label { display: block; margin-bottom: 6px; color: #555860; font-size: 12px; font-weight: 600; }
.export-field { display: block; width: 100%; min-height: 44px; border: 1px solid #d9dbe0; border-radius: 8px; background: #fff; padding: 10px 12px; color: #33353a; font-family: inherit; font-size: 14px; line-height: 20px; transition: border-color 0.15s, box-shadow 0.15s; }
.export-field::placeholder { color: #a0a2a8; }
.export-field:hover { border-color: #bfc2c8; }
.export-field:focus { border-color: #c8102e; outline: none; box-shadow: 0 0 0 3px rgba(200, 16, 46, 0.12); }
.export-check { height: 16px; width: 16px; flex-shrink: 0; accent-color: #c8102e; }
.row-hover { transition: background 0.15s; }
.row-hover:hover { background: #f7f7f8; }

.token { display: inline-flex; align-items: center; border-radius: 999px; background: #f4f5f7; padding: 4px 10px; font-size: 12px; font-weight: 600; color: #62656d; }
.token-removable { background: #fce8eb; color: #a10e24; transition: background 0.15s; }
.token-removable:hover { background: #f9d9de; }
.tool-btn { border: 1px solid #d9dbe0; border-radius: 8px; background: #fff; padding: 6px 12px; font-size: 12px; font-weight: 600; color: #44474e; transition: background 0.15s; }
.tool-btn:hover { background: #f7f7f8; }

.primary, .secondary { display: inline-flex; min-height: 42px; align-items: center; justify-content: center; border-radius: 10px; padding: 0 16px; font-size: 14px; font-weight: 600; transition: background 0.15s, border-color 0.15s; }
.primary { background: #c8102e; color: #fff; }
.primary:hover:not(:disabled) { background: #a10e24; }
.primary:disabled { opacity: 0.5; cursor: not-allowed; }
.secondary { border: 1px solid #d9dbe0; background: #fff; color: #33353a; }
.secondary:hover { background: #f7f7f8; }
</style>
