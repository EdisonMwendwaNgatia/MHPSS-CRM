<template>
	<div class="export-select">
		<button
			ref="trigger"
			type="button"
			class="sel-trigger"
			:class="open ? 'sel-open' : ''"
			aria-haspopup="listbox"
			:aria-expanded="open"
			:aria-label="ariaLabel"
			@click="toggle"
			@keydown.down.prevent="openMenu"
			@keydown.up.prevent="openMenu"
		>
			<span class="truncate font-medium text-[#33353A]">{{ selected?.label ?? placeholder }}</span>
			<ChevronDown :size="16" class="shrink-0 text-[#737780] transition-transform" :class="open ? 'rotate-180' : ''" />
		</button>

		<Teleport to="body">
			<div v-if="open" ref="menu" class="sel-menu" :style="menuStyle" role="listbox" :aria-label="ariaLabel">
				<div v-if="searchable" class="border-b border-[#ECEDEF] p-2">
					<span class="flex h-9 items-center gap-2 rounded-lg bg-[#F4F5F7] px-3">
						<Search :size="15" class="shrink-0 text-[#858891]" />
						<input ref="searchInput" v-model="term" type="search" placeholder="Search" class="min-w-0 flex-1 border-0 bg-transparent text-sm text-[#33353A] outline-none placeholder:text-[#A0A2A8] focus:ring-0" @input="active = 0" />
					</span>
				</div>
				<div ref="list" class="sel-list">
					<button
						v-for="(option, index) in visible"
						:key="String(option.value)"
						type="button"
						role="option"
						:aria-selected="option.value === modelValue"
						:data-idx="index"
						class="sel-option"
						:class="[option.value === modelValue ? 'sel-selected' : '', index === active && option.value !== modelValue ? 'sel-active' : '']"
						@mouseenter="active = index"
						@click="choose(option)"
					>
						<span class="truncate">{{ option.label }}</span>
						<Check v-if="option.value === modelValue" :size="16" class="shrink-0 text-[#C8102E]" />
					</button>
					<p v-if="!visible.length" class="px-3 py-6 text-center text-sm text-[#858891]">No matches found.</p>
				</div>
			</div>
		</Teleport>
	</div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, watch } from "vue"
import { Check, ChevronDown, Search } from "lucide-vue-next"

const props = defineProps({
	modelValue: { type: [String, Number, Boolean], default: "" },
	options: { type: Array, default: () => [] }, // [{ value, label }]
	placeholder: { type: String, default: "Select" },
	ariaLabel: { type: String, default: "Select an option" },
})
const emit = defineEmits(["update:modelValue"])

const open = ref(false)
const term = ref("")
const active = ref(0)
const trigger = ref(null)
const menu = ref(null)
const list = ref(null)
const searchInput = ref(null)
const menuStyle = ref({})

const selected = computed(() => props.options.find((option) => option.value === props.modelValue))
const searchable = computed(() => props.options.length > 8)
const visible = computed(() => {
	const query = term.value.trim().toLowerCase()
	return query ? props.options.filter((option) => String(option.label).toLowerCase().includes(query)) : props.options
})

function place() {
	const el = trigger.value
	if (!el) return
	const rect = el.getBoundingClientRect()
	const below = window.innerHeight - rect.bottom - 12
	const above = rect.top - 12
	const openUp = below < 240 && above > below
	const style = { position: "fixed", left: `${rect.left}px`, width: `${Math.max(rect.width, 200)}px`, maxHeight: `${Math.max(160, Math.min(340, openUp ? above : below))}px`, zIndex: 110 }
	if (openUp) style.bottom = `${window.innerHeight - rect.top + 6}px`
	else style.top = `${rect.bottom + 6}px`
	menuStyle.value = style
}

function openMenu() {
	if (open.value) return
	open.value = true
	term.value = ""
	place()
	active.value = Math.max(0, props.options.findIndex((option) => option.value === props.modelValue))
	nextTick(() => {
		searchInput.value?.focus()
		scrollActive()
	})
}
function closeMenu() { open.value = false }
function toggle() { open.value ? closeMenu() : openMenu() }
function choose(option) {
	emit("update:modelValue", option.value)
	closeMenu()
	trigger.value?.focus()
}
function scrollActive() {
	list.value?.querySelector(`[data-idx="${active.value}"]`)?.scrollIntoView({ block: "nearest" })
}

function onKeydown(event) {
	if (event.key === "Escape") {
		event.preventDefault()
		event.stopPropagation()
		closeMenu()
		trigger.value?.focus()
	} else if (event.key === "ArrowDown") {
		event.preventDefault()
		active.value = Math.min(visible.value.length - 1, active.value + 1)
		nextTick(scrollActive)
	} else if (event.key === "ArrowUp") {
		event.preventDefault()
		active.value = Math.max(0, active.value - 1)
		nextTick(scrollActive)
	} else if (event.key === "Enter" && open.value) {
		event.preventDefault()
		if (visible.value[active.value]) choose(visible.value[active.value])
	}
}
function onPointerDown(event) {
	if (trigger.value?.contains(event.target) || menu.value?.contains(event.target)) return
	closeMenu()
}

watch(open, (isOpen) => {
	if (isOpen) {
		document.addEventListener("mousedown", onPointerDown)
		document.addEventListener("keydown", onKeydown, true)
		window.addEventListener("resize", place)
		window.addEventListener("scroll", place, true)
	} else {
		document.removeEventListener("mousedown", onPointerDown)
		document.removeEventListener("keydown", onKeydown, true)
		window.removeEventListener("resize", place)
		window.removeEventListener("scroll", place, true)
	}
})
onBeforeUnmount(() => {
	document.removeEventListener("mousedown", onPointerDown)
	document.removeEventListener("keydown", onKeydown, true)
	window.removeEventListener("resize", place)
	window.removeEventListener("scroll", place, true)
})
</script>

<style scoped>
/* Same control as the counsellor picker on the Session management page */
.sel-trigger { display: flex; width: 100%; height: 44px; align-items: center; justify-content: space-between; gap: 12px; border: 1px solid #d9dbe0; border-radius: 8px; background: #fff; padding: 0 14px; text-align: left; font-size: 14px; color: #33353a; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.03); transition: border-color 0.15s, box-shadow 0.15s; }
.sel-trigger:hover { border-color: #bfc2c8; }
.sel-trigger:focus-visible, .sel-open { outline: none; border-color: #c8102e; box-shadow: 0 0 0 3px rgba(200, 16, 46, 0.1); }

.sel-menu { display: flex; flex-direction: column; overflow: hidden; border: 1px solid #e4e6ea; border-radius: 12px; background: #fff; box-shadow: 0 12px 30px rgba(31, 35, 45, 0.14); }
.sel-list { min-height: 0; flex: 1; overflow-y: auto; padding: 6px; }
.sel-option { display: flex; width: 100%; align-items: center; justify-content: space-between; gap: 12px; border-radius: 8px; padding: 10px 12px; text-align: left; font-size: 14px; color: #44474e; transition: background 0.12s; }
.sel-active { background: #f7f7f8; }
.sel-selected { background: #fce8eb; color: #a10e24; font-weight: 600; }
</style>
