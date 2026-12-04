<template>
	<button v-if="as === 'button'" :type="type" class="action-button" :class="`action-button-${variant}`" v-bind="$attrs">
		<slot />
	</button>
	<RouterLink v-else :to="to" class="action-button" :class="`action-button-${variant}`" v-bind="$attrs">
		<slot />
	</RouterLink>
</template>

<script setup>
import { RouterLink } from "vue-router"

defineProps({
	as: { type: String, default: "button", validator: (value) => ["button", "link"].includes(value) },
	to: { type: [String, Object], default: undefined },
	type: { type: String, default: "button" },
	variant: { type: String, default: "primary", validator: (value) => ["primary", "secondary"].includes(value) },
})
</script>

<style scoped>
.action-button {
	display: inline-flex;
	min-height: 42px;
	align-items: center;
	justify-content: center;
	gap: 8px;
	border: 1px solid transparent;
	border-radius: 8px;
	padding: 0 16px;
	font-size: 14px;
	font-weight: 600;
	line-height: 20px;
	text-decoration: none;
	white-space: nowrap;
	box-shadow: 0 1px 2px rgba(20, 25, 35, 0.08);
	transition: background 0.15s, border-color 0.15s, color 0.15s, box-shadow 0.15s;
}
.action-button:focus-visible { outline: none; box-shadow: 0 0 0 3px rgba(200, 16, 46, 0.2); }
.action-button:disabled { cursor: not-allowed; opacity: 0.6; }
.action-button-primary { background: #c8102e; color: #fff; }
.action-button-primary:hover:not(:disabled) { background: #a10e24; }
.action-button-secondary { border-color: #d9dbe0; background: #fff; color: #33353a; }
.action-button-secondary:hover:not(:disabled) { border-color: #c8102e; color: #a10e24; }
</style>
