<template>
	<main class="min-h-[calc(100vh-68px)] bg-white px-4 py-6 text-[#25272B] sm:px-6 lg:px-8 lg:py-8">
		<div class="mx-auto max-w-[1440px]">
			<!-- Header -->
			<div class="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
				<div>
					<p class="text-sm font-medium text-[#737780]">{{ analysis.data?.scope || 'Programme' }} · {{ activeSection?.title || 'Overview' }}</p>
					<h1 class="mt-1 text-2xl font-semibold tracking-tight text-[#25272B] sm:text-[28px]">Analytics</h1>
					<p class="mt-1 text-sm text-[#737780]">Counts and distributions for client profiles, verified baselines and completed sessions.</p>
				</div>
				<div v-if="analysis.data" class="no-print flex flex-wrap gap-2 self-start sm:self-auto">
					<ActionButton v-if="defaultCount" variant="secondary" @click="resetDefaults"><RotateCcw :size="16" /> Reset chart defaults <span class="count-pill">{{ defaultCount }}</span></ActionButton>
					<ActionButton variant="secondary" :aria-expanded="filtersOpen" @click="filtersOpen = !filtersOpen">
						<SlidersHorizontal :size="16" /> Filters <span v-if="activeCount" class="count-pill">{{ activeCount }}</span>
						<ChevronDown :size="14" class="transition" :class="filtersOpen ? 'rotate-180' : ''" />
					</ActionButton>
					<ActionButton @click="exportOpen = true"><Download :size="16" /> Export data</ActionButton>
				</div>
			</div>

			<!-- Filters: each tab keeps its own set -->
			<AnalysisFilters
				v-if="analysis.data"
				v-model:open="filtersOpen"
				:tab="tab"
				:options="filterOptions"
				:model-value="tabFilters"
				:scope="analysis.data?.scope"
				:loading="analysis.loading"
				@apply="applyFilters"
				@clear="clearFilters"
			/>

			<ErrorMessage class="mt-4" :message="analysis.error" />
			<div v-if="analysis.loading && !ready" class="card-soft mt-5 px-5 py-12"><PageLoader /></div>

			<div v-if="noMatches" class="no-print mt-5 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#E4E6EA] bg-[#F4F5F7] px-5 py-4" role="status">
				<div>
					<p class="text-sm font-semibold text-[#25272B]">No records match these filters</p>
					<p class="mt-0.5 text-xs text-[#737780]">Widen the date range or remove a filter to see data again.</p>
				</div>
				<ActionButton variant="secondary" @click="clearFilters">Clear filters</ActionButton>
			</div>

			<template v-if="ready">
				<div class="mt-6 transition-opacity duration-200" :class="analysis.loading ? 'pointer-events-none opacity-60' : ''" :aria-busy="analysis.loading">
					<template v-for="s in sections" :key="s.key">
						<section v-show="tab === s.key" class="print-show" :aria-label="s.title">
						<!-- ============ BASELINE ============ -->
						<template v-if="s.key === 'baseline'">
							<div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
								<div v-for="kpi in baselineKpis" :key="kpi.label" class="kpi">
									<div class="kpi-head"><span class="kpi-label">{{ kpi.label }}</span><span class="kpi-icon" :class="kpi.tone"><component :is="kpi.icon" :size="18" /></span></div>
									<strong class="kpi-value">{{ kpi.value }}</strong>
									<span v-if="kpi.hint" class="kpi-hint">{{ kpi.hint }}</span>
								</div>
							</div>

							<template v-for="g in baselineGroups" :key="g.key">
								<div class="sec-label">{{ g.title }}</div>
								<div class="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
									<article v-for="chart in baselineCharts[g.key]" :key="chart.title" class="viz-card">
										<header class="card-head"><h3 class="text-sm font-semibold">{{ chart.title }}</h3></header>
										<div class="space-y-3 px-5 pb-5">
											<div v-for="row in chart.rows" :key="row.name" class="flex items-center gap-3 text-xs">
												<span class="w-28 shrink-0 truncate text-[#555860]" :title="row.name">{{ row.name }}</span>
												<div class="track"><div class="fill" :style="{ width: `${row.pct}%`, background: grad(g.color) }"></div></div>
												<strong class="w-20 text-right font-semibold tabular-nums">{{ row.count }} · {{ row.pct }}%</strong>
											</div>
											<p v-if="!chart.rows.length" class="py-4 text-center text-sm text-[#858891]">No responses recorded.</p>
										</div>
									</article>
								</div>
							</template>

							<section class="viz-card mt-4">
								<header class="card-head"><div><h3 class="text-sm font-semibold">Scholar records</h3><p class="mt-0.5 text-xs text-[#858891]">{{ baselineScholars.length }} verified baseline profiles · select a scholar to inspect their answers</p></div></header>
								<div class="overflow-x-auto px-3 pb-4">
									<table class="w-full min-w-[760px] text-left text-sm">
										<thead><tr class="text-[11px] font-semibold uppercase tracking-wide text-[#858891]"><th class="px-4 py-3">Scholar</th><th class="px-4 py-3">Cohort</th><th class="px-4 py-3">Age</th><th class="px-4 py-3">Gender</th><th class="px-4 py-3">Institution</th><th class="px-4 py-3">Programme</th></tr></thead>
										<tbody>
											<tr v-for="scholar in baselineScholars" :key="scholar.name" tabindex="0" class="row-hover cursor-pointer" @click="selectedBaselineScholar = scholar" @keydown.enter="selectedBaselineScholar = scholar">
												<td class="rounded-l-2xl px-4 py-3 font-medium text-[#33353A]">{{ scholar.scholar_code || scholar.full_name }}</td>
												<td class="px-4 py-3 text-[#555860]">{{ scholar.cohort || '—' }}</td>
												<td class="px-4 py-3 text-[#555860]">{{ scholar.age ?? '—' }}</td>
												<td class="px-4 py-3 text-[#555860]">{{ scholar.gender || '—' }}</td>
												<td class="px-4 py-3 text-[#555860]">{{ scholar.institution || '—' }}</td>
												<td class="rounded-r-2xl px-4 py-3 text-[#555860]">{{ scholar.course_programme || scholar.study_programme || scholar.study_program || '—' }}</td>
											</tr>
											<tr v-if="!baselineScholars.length"><td colspan="6" class="px-5 py-8 text-center text-sm text-[#858891]">No verified baseline profiles yet.</td></tr>
										</tbody>
									</table>
								</div>
							</section>

							<div v-if="selectedBaselineScholar" class="fixed inset-0 z-40 flex justify-end bg-[#25272B]/40 backdrop-blur-[2px]" @click.self="selectedBaselineScholar = null">
								<aside class="h-full w-full max-w-xl overflow-y-auto rounded-l-[32px] bg-white p-5 shadow-xl sm:p-7" role="dialog" aria-modal="true" aria-label="Scholar baseline profile">
									<div class="flex items-start justify-between gap-4">
										<div>
											<span class="chip">Baseline cycle {{ selectedBaselineScholar.cycle }}</span>
											<h3 class="mt-3 text-xl font-semibold">{{ selectedBaselineScholar.full_name }}</h3>
											<p class="mt-1 text-sm text-[#737780]">{{ selectedBaselineScholar.scholar_code }}</p>
										</div>
										<button class="btn btn-secondary" @click="selectedBaselineScholar = null">Close</button>
									</div>
									<div v-for="group in selectedScholarGroups" :key="group.title" class="mt-5 rounded-3xl bg-[#F4F5F7] p-5">
										<h4 class="text-xs font-semibold uppercase tracking-wide text-[#A10E24]">{{ group.title }}</h4>
										<dl class="mt-3 grid grid-cols-[minmax(0,1fr)_minmax(0,1.2fr)] gap-x-4 gap-y-3 text-sm">
											<template v-for="item in group.rows" :key="item.label"><dt class="text-[#737780]">{{ item.label }}</dt><dd class="m-0 whitespace-pre-line break-words font-medium text-[#25272B]">{{ item.value }}</dd></template>
										</dl>
									</div>
									<router-link :to="{ name: 'ProgrammeClientDetail', params: { name: selectedBaselineScholar.name } }" class="btn btn-dark mt-6">Open full client record</router-link>
								</aside>
							</div>
						</template>

						<!-- ============ OVERVIEW ============ -->
						<template v-if="s.key === 'overview'">
							<div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
								<div v-for="kpi in overviewKpis" :key="kpi.label" class="kpi">
									<div class="kpi-head"><span class="kpi-label">{{ kpi.label }}</span><span class="kpi-icon" :class="kpi.tone"><component :is="kpi.icon" :size="18" /></span></div>
									<strong class="kpi-value">{{ kpi.value }}</strong>
									<span v-if="kpi.hint" class="kpi-hint">{{ kpi.hint }}</span>
								</div>
							</div>

							<div class="sec-label">A. Programme delivery</div>
							<div class="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
								<!-- Pipeline as capsules (fill height = true percentage) -->
								<article class="viz-card">
									<header class="card-head"><div><h3 class="text-sm font-semibold">Programme pipeline</h3><p class="mt-0.5 text-xs text-[#858891]">From registration to delivered sessions</p></div></header>
									<div class="flex h-56 items-stretch gap-3 px-5">
										<div
											v-for="row in pipeline" :key="row.name" class="capsule"
											:style="{ '--h': `${row.pct}%`, '--min': row.value ? '6px' : '0px' }"
											:title="`${row.name}: ${row.value} (${row.pct}%)`"
										>
											<span class="capsule-badge" :class="row.pct >= 80 ? 'capsule-badge-in' : 'capsule-badge-out'">{{ row.value }}</span>
											<div class="capsule-fill" style="background: linear-gradient(0deg, #C8102E, #D93A52)"></div>
										</div>
									</div>
									<div class="flex gap-3 px-5 pt-2">
										<span v-for="row in pipeline" :key="row.name" class="min-w-0 flex-1 text-center text-[11px] leading-4 text-[#858891]">{{ row.name }}<b class="mt-0.5 block font-semibold text-[#25272B]">{{ row.pct }}%</b></span>
									</div>
									<p class="px-5 pb-5 pt-3 text-xs text-[#858891]">Percentages are shares of registered clients.</p>
								</article>

								<!-- Coverage as tiles -->
								<article class="viz-card">
									<header class="card-head"><div><h3 class="text-sm font-semibold">Coverage rates</h3><p class="mt-0.5 text-xs text-[#858891]">How far each service reaches</p></div></header>
									<div class="grid grid-cols-2 gap-3 px-5">
										<div v-for="row in coverage" :key="row.name" class="tile tile-purple">
											<span class="text-xs text-[#555860]">{{ row.name }}</span>
											<strong class="mt-1 block text-2xl font-semibold leading-8 tabular-nums">{{ row.pct }}%</strong>
											<div class="mt-2 h-1.5 overflow-hidden rounded-full bg-white/70"><div class="bar-fill h-full rounded-full" :style="{ '--w': `${row.pct}%`, background: '#C8102E' }"></div></div>
										</div>
									</div>
									<ul class="space-y-1 px-5 pb-5 pt-4 text-xs text-[#858891]"><li v-for="row in coverage" :key="row.name">{{ row.detail }}</li></ul>
								</article>

								<article class="viz-card md:col-span-2 xl:col-span-1">
									<header class="card-head"><div><h3 class="text-sm font-semibold">Key insights</h3><p class="mt-0.5 text-xs text-[#858891]">Generated from the figures</p></div></header>
									<ul class="space-y-1 px-3 pb-4">
										<li v-for="(text, n) in insights" :key="n" class="row-hover flex items-start gap-3 rounded-2xl px-3 py-2.5 text-[13px] leading-5 text-[#44474E]"><span class="mt-[7px] h-2 w-2 shrink-0 rounded-full" :style="{ background: PALETTE[n % 3] }"></span>{{ text }}</li>
										<li v-if="!insights.length" class="px-5 py-8 text-center text-sm text-[#858891]">No insights available yet.</li>
									</ul>
								</article>
							</div>

							<template v-if="glance.length">
								<div class="sec-label">B. At a glance</div>
								<div class="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
									<article v-for="g in glance" :key="g.key" class="viz-card">
										<header class="card-head"><div><h3 class="text-sm font-semibold">{{ g.title }}</h3><p class="mt-0.5 text-xs text-[#858891]">{{ g.total }} responses</p></div></header>
										<div class="px-5 pb-5">
											<div class="flex h-8 gap-1 overflow-hidden rounded-full bg-[#ECEAE4] p-1">
												<span v-for="seg in g.grouped" :key="seg.name" class="stack-seg h-full rounded-full" :style="{ width: `${seg.share}%`, background: seg.color }" :title="`${seg.name}: ${seg.count} (${seg.pct}%)`"></span>
											</div>
											<div class="mt-4 space-y-2">
												<div v-for="seg in g.grouped" :key="seg.name" class="flex items-center justify-between gap-2 text-xs">
													<span class="flex min-w-0 items-center gap-2"><i class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ background: seg.color }"></i><span class="truncate text-[#555860]">{{ seg.name }}</span></span>
													<strong class="shrink-0 font-semibold tabular-nums">{{ seg.pct }}% ({{ seg.count }})</strong>
												</div>
											</div>
										</div>
									</article>
								</div>
							</template>
						</template>

						<!-- ============ CLIENTS KPIs ============ -->
						<div v-if="s.key === 'clients'" class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
							<div v-for="kpi in clientKpis" :key="kpi.label" class="kpi">
								<div class="kpi-head"><span class="kpi-label">{{ kpi.label }}</span><span class="kpi-icon" :class="kpi.tone"><component :is="kpi.icon" :size="18" /></span></div>
								<strong class="kpi-value">{{ kpi.value }}</strong>
								<span v-if="kpi.hint" class="kpi-hint">{{ kpi.hint }}</span>
							</div>
						</div>

						<!-- ============ SESSIONS ============ -->
						<template v-if="s.key === 'sessions'">
							<div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 2xl:grid-cols-7">
								<div v-for="kpi in sessionKpis" :key="kpi.label" class="kpi">
									<div class="kpi-head"><span class="kpi-label">{{ kpi.label }}</span><span class="kpi-icon" :class="kpi.tone"><component :is="kpi.icon" :size="18" /></span></div>
									<strong class="kpi-value">{{ kpi.value }}</strong>
									<span v-if="kpi.hint" class="kpi-hint">{{ kpi.hint }}</span>
								</div>
							</div>
							<article class="viz-card mt-4">
								<header class="card-head">
									<div><h3 class="text-sm font-semibold">Scholars and sessions</h3><p class="mt-0.5 text-xs text-[#858891]">Completed sessions by scholar, including follow-ups</p></div>
									<span v-if="scholarSessionRows.length" class="chip">{{ scholarSessionRows.length }} scholars</span>
								</header>
								<div class="px-5 pb-5">
									<div class="max-h-96 overflow-auto rounded-lg border border-[#E4E6EA]">
										<table class="w-full table-fixed text-sm">
											<thead><tr class="text-[11px] font-semibold uppercase tracking-wide text-[#555860]"><th class="sticky top-0 w-2/5 border-b border-[#E4E6EA] bg-[#F4F5F7] px-4 py-3 text-left">Scholar</th><th class="sticky top-0 w-1/5 border-b border-l border-[#E4E6EA] bg-[#F4F5F7] px-4 py-3 text-left">Participant code</th><th class="sticky top-0 w-1/5 border-b border-l border-[#E4E6EA] bg-[#F4F5F7] px-4 py-3 text-center">Sessions</th><th class="sticky top-0 w-1/5 border-b border-l border-[#E4E6EA] bg-[#F4F5F7] px-4 py-3 text-center">Follow-ups</th></tr></thead>
											<tbody>
												<tr v-for="row in scholarSessionRows" :key="row.client_id" class="row-hover">
													<td class="border-b border-[#ECEDEF] px-4 py-3 font-medium text-[#33353A]"><router-link :to="{ name: 'ProgrammeClientDetail', params: { name: row.client_id }, query: { tab: 'history' } }" class="block truncate text-[#A10E24] hover:underline" :title="row.full_name">{{ row.full_name }}</router-link></td>
													<td class="border-b border-l border-[#ECEDEF] px-4 py-3 text-[#555860]">{{ row.scholar_code }}</td>
													<td class="border-b border-l border-[#ECEDEF] px-4 py-3 text-center font-semibold tabular-nums text-[#25272B]">{{ row.sessions }}</td>
													<td class="border-b border-l border-[#ECEDEF] px-4 py-3 text-center font-semibold tabular-nums text-[#25272B]">{{ row.followup_sessions }}</td>
												</tr>
												<tr v-if="!scholarSessionRows.length"><td colspan="4" class="px-4 py-8 text-center text-sm text-[#858891]">No scholar sessions recorded.</td></tr>
											</tbody>
										</table>
									</div>
								</div>
							</article>

							<div class="mt-4 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
								<!-- Line chart -->
								<article class="viz-card md:col-span-2">
									<header class="card-head">
										<div><h3 class="text-sm font-semibold">Sessions per month</h3><p class="mt-0.5 text-xs text-[#858891]">Completed sessions, monthly and cumulative</p></div>
										<div class="flex items-center gap-4 text-xs text-[#555860]">
											<span class="flex items-center gap-1.5"><i class="h-2 w-2 rounded-full bg-[#C8102E]"></i>Monthly</span>
											<span class="flex items-center gap-1.5"><i class="h-2 w-2 rounded-full bg-[#C9A227]"></i>Cumulative</span>
										</div>
									</header>
									<div v-if="monthChart" class="px-5 pb-5">
										<div class="relative h-56" @mouseleave="activeMonth = null">
											<svg viewBox="0 0 600 200" preserveAspectRatio="none" class="absolute inset-0 h-full w-full overflow-visible" aria-hidden="true">
												<defs>
													<linearGradient id="month-fill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#C8102E" stop-opacity=".28" /><stop offset="1" stop-color="#C8102E" stop-opacity="0" /></linearGradient>
												</defs>
												<line v-for="n in 4" :key="n" x1="0" x2="600" :y1="n * 40" :y2="n * 40" stroke="#ECEDEF" stroke-width="1" vector-effect="non-scaling-stroke" />
												<path :d="monthChart.area" fill="url(#month-fill)" />
												<path :d="monthChart.cumLine" fill="none" stroke="#C9A227" stroke-width="2.5" stroke-linecap="round" vector-effect="non-scaling-stroke" />
												<path :d="monthChart.line" fill="none" stroke="#C8102E" stroke-width="2.5" stroke-linecap="round" vector-effect="non-scaling-stroke" />
											</svg>
											<div class="absolute inset-y-0 border-l border-dashed border-[#25272B]/40" :style="{ left: `${monthChart.pts[activeIdx].xp}%` }"></div>
											<span class="chart-dot" :style="{ left: `${monthChart.pts[activeIdx].xp}%`, top: `${monthChart.pts[activeIdx].ycp}%`, borderColor: '#C9A227' }"></span>
											<span class="chart-dot" :style="{ left: `${monthChart.pts[activeIdx].xp}%`, top: `${monthChart.pts[activeIdx].yp}%`, borderColor: '#C8102E' }"></span>
											<div class="pointer-events-none absolute top-0 flex -translate-x-1/2 gap-2" :style="{ left: `${Math.min(86, Math.max(14, monthChart.pts[activeIdx].xp))}%` }">
												<span class="tip"><i class="bg-[#C8102E]"></i>{{ monthChart.pts[activeIdx].count }}</span>
												<span class="tip"><i class="bg-[#C9A227]"></i>{{ monthChart.pts[activeIdx].cum }}</span>
											</div>
											<div class="absolute inset-0 flex">
												<button v-for="(p, i) in monthChart.pts" :key="p.key" type="button" class="h-full flex-1 cursor-crosshair" :aria-label="`${p.label}: ${p.count} sessions`" @mouseenter="activeMonth = i" @focus="activeMonth = i"></button>
											</div>
										</div>
										<div class="mt-3 flex">
											<span v-for="(p, i) in monthChart.pts" :key="p.key" class="flex flex-1 justify-center text-xs text-[#858891]"><span class="rounded-full px-2.5 py-0.5 transition" :class="i === activeIdx ? 'bg-[#25272B] font-semibold text-white' : ''">{{ p.label }}</span></span>
										</div>
									</div>
									<p v-else class="p-8 text-center text-sm text-[#858891]">No completed sessions recorded.</p>
								</article>

								<article class="viz-card">
									<header class="card-head"><div><h3 class="text-sm font-semibold">Scholar breakdown</h3><p class="mt-0.5 text-xs text-[#858891]">Scholars grouped by sessions received</p></div></header>
									<div class="space-y-3 px-5 pb-5">
										<div v-for="row in frequencyRows" :key="row.label" class="flex items-center gap-3 text-xs">
											<span class="w-20 shrink-0 text-[#555860]">{{ row.label }}</span>
											<div class="track"><div class="fill" :style="{ width: `${row.count / maxFrequency * 100}%`, background: grad('#C8102E') }"></div></div>
											<strong class="w-20 text-right font-semibold">{{ row.count }} scholars</strong>
										</div>
										<p v-if="!frequencyRows.length" class="text-center text-sm text-[#858891]">No scholar sessions recorded.</p>
									</div>
								</article>

								<article class="viz-card">
									<header class="card-head"><div><h3 class="text-sm font-semibold">Sessions by gender</h3><p class="mt-0.5 text-xs text-[#858891]">Share of completed sessions</p></div></header>
									<div v-if="sessionGenderRows.length" class="flex flex-col items-center gap-5 px-5 pb-5 sm:flex-row">
										<div class="relative aspect-square w-36 shrink-0">
											<div class="h-full w-full rounded-full" :style="{ background: sessionGenderPie }" role="img" :aria-label="`Sessions by gender: ${sessionGenderRows.map((row) => `${row.name} ${pct(row.count, sessionGenderTotal)}%`).join(', ')}`"></div>
											<div class="absolute inset-[22%] flex flex-col items-center justify-center rounded-full bg-white"><span class="text-xl font-semibold tabular-nums">{{ sessionGenderTotal }}</span><span class="text-[11px] text-[#858891]">sessions</span></div>
										</div>
										<ul class="w-full space-y-2 text-xs">
											<li v-for="row in sessionGenderRows" :key="row.name" class="flex items-center justify-between gap-3"><span class="flex min-w-0 items-center gap-2"><i class="h-2.5 w-2.5 shrink-0 rounded-full" :class="row.color"></i><span class="truncate text-[#555860]">{{ row.name }}</span></span><strong class="shrink-0 font-semibold tabular-nums">{{ row.count }} · {{ pct(row.count, sessionGenderTotal) }}%</strong></li>
										</ul>
									</div>
									<p v-else class="p-8 text-center text-sm text-[#858891]">No gender data recorded.</p>
								</article>

								<!-- Sessions per college: ranked list -->
								<article v-for="group in sessionBarGroups" :key="group.title" class="viz-card">
									<header class="card-head"><div><h3 class="text-sm font-semibold">{{ group.title }}</h3><p class="mt-0.5 text-xs text-[#858891]">Ranked by completed sessions</p></div></header>
									<ul class="max-h-80 space-y-1 overflow-y-auto px-3 pb-4">
										<li v-for="(row, i) in group.rows" :key="row.name" class="flex items-center justify-between gap-3 rounded-2xl px-3 py-2.5 text-xs" :class="i === 0 ? 'bg-gradient-to-r from-[#FCE8EB] to-white' : 'row-hover'">
											<span class="flex min-w-0 items-center gap-3"><span class="flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-[11px] font-semibold" :class="i === 0 ? 'bg-[#C8102E] text-white' : 'bg-[#ECEAE4] text-[#555860]'">{{ i + 1 }}</span><span class="whitespace-normal break-words leading-4 text-[#33353A]" :title="row.name">{{ row.name }}</span></span>
											<strong class="shrink-0 font-semibold tabular-nums">{{ row.count }} <span class="font-normal text-[#858891]">· {{ pct(row.count, group.total) }}%</span></strong>
										</li>
										<li v-if="!group.rows.length" class="py-6 text-center text-sm text-[#858891]">No data recorded.</li>
									</ul>
								</article>

								<article class="viz-card">
									<header class="card-head"><div><h3 class="text-sm font-semibold">Session mode</h3><p class="mt-0.5 text-xs text-[#858891]">Share of completed sessions</p></div></header>
									<div class="px-5 pb-5">
										<div class="flex h-8 gap-1 overflow-hidden rounded-full bg-[#ECEAE4] p-1"><div v-for="row in modeRows" :key="row.name" class="rounded-full" :class="row.color" :style="{ width: `${pct(row.count, done)}%` }"></div></div>
										<div class="mt-4 space-y-2"><div v-for="row in modeRows" :key="row.name" class="flex items-center justify-between gap-2 text-xs"><span class="flex items-center gap-2 text-[#555860]"><i class="h-2.5 w-2.5 rounded-full" :class="row.color"></i>{{ row.name }}</span><strong class="font-semibold">{{ pct(row.count, done) }}% ({{ row.count }})</strong></div></div>
									</div>
								</article>

								<article class="viz-card md:col-span-2 xl:col-span-3">
									<header class="card-head">
										<div>
											<h3 class="text-sm font-semibold">Counsellors and cases</h3>
											<p class="mt-0.5 text-xs text-[#858891]">Cases are unique scholars; sessions are completed records</p>
										</div>
										<span v-if="counsellorRows.length" class="chip">
											{{ counsellorRows.length }} counsellors · {{ avgCasesPerCounsellor }} avg cases
										</span>
									</header>

									<div class="px-5 pb-5">
										<div class="max-h-96 overflow-auto rounded-lg border border-[#E4E6EA]">
											<table class="w-full table-fixed text-sm">
												<thead>
													<tr class="text-[11px] font-semibold uppercase tracking-wide text-[#555860]">
														<th class="sticky top-0 w-1/2 border-b border-[#E4E6EA] bg-[#F4F5F7] px-4 py-3 text-left">Counsellor</th>
														<th class="sticky top-0 w-1/4 border-b border-l border-[#E4E6EA] bg-[#F4F5F7] px-4 py-3 text-center">Cases</th>
														<th class="sticky top-0 w-1/4 border-b border-l border-[#E4E6EA] bg-[#F4F5F7] px-4 py-3 text-center">Sessions</th>
													</tr>
												</thead>
												<tbody>
													<tr v-for="row in counsellorRows" :key="row.counsellor" class="row-hover">
														<td class="border-b border-[#ECEDEF] px-4 py-3 font-medium text-[#33353A]">
															<span class="block truncate" :title="row.counsellor">{{ row.counsellor }}</span>
														</td>
														<td class="border-b border-l border-[#ECEDEF] px-4 py-3 text-center font-semibold tabular-nums text-[#25272B]">{{ row.clients }}</td>
														<td class="border-b border-l border-[#ECEDEF] px-4 py-3 text-center font-semibold tabular-nums text-[#25272B]">{{ row.sessions }}</td>
													</tr>
													<tr v-if="!counsellorRows.length">
														<td colspan="3" class="px-4 py-8 text-center text-sm text-[#858891]">No counsellor sessions recorded.</td>
													</tr>
												</tbody>
											</table>
										</div>
									</div>
								</article>
							</div>

							<article class="viz-card mt-4">
								<header class="card-head"><div><h3 class="text-sm font-semibold">Counsellor observation summary</h3><p class="mt-0.5 text-xs text-[#858891]">Percent of recorded answers; blank responses are excluded</p></div></header>
								<div class="space-y-5 px-5 pb-5">
									<div v-for="question in observationRows" :key="question.field">
										<p class="mb-2 text-sm font-medium text-[#33353A]">{{ question.label }} <span class="text-xs font-normal text-[#858891]">({{ question.responses }} responses)</span></p>
										<div class="flex h-7 gap-1 overflow-hidden rounded-full bg-[#ECEAE4] p-1">
											<div v-for="(item, answer) in question.percentages" :key="answer" class="flex items-center justify-center overflow-hidden rounded-full text-[10px] font-semibold text-white" :class="observationColor(answer)" :style="{ width: `${item}%` }" :title="`${answer}: ${item}%`">{{ item >= 12 ? `${answer} ${item}%` : '' }}</div>
										</div>
										<div class="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-[#737780]"><span v-for="(item, answer) in question.percentages" :key="answer">{{ answer }} {{ item }}%</span></div>
									</div>
								</div>
							</article>
						</template>

						<!-- ============ OVERVIEW + CLIENTS: grouped chart cards ============ -->
						<template v-if="s.key === 'overview' || s.key === 'clients'">
							<template v-for="g in groupsFor(s)" :key="g.title">
								<div class="sec-label">{{ g.title }}</div>
								<div class="grid min-w-0 gap-4 md:grid-cols-2 xl:grid-cols-3" :class="g.cards.length === 1 && g.cards[0].wide ? 'xl:grid-cols-1' : ''">
									<article v-for="c in g.cards" :key="c.key" class="viz-card min-w-0">
										<header class="card-head">
											<div class="min-w-0">
												<h3 class="truncate text-sm font-semibold">{{ c.title }}</h3>
												<p class="mt-0.5 truncate text-xs text-[#858891]">{{ c.subtitle || (c.total !== undefined ? `${c.total} responses` : '') }}</p>
											</div>
											<!-- Click to switch, double-click to pin as this card's default -->
											<div v-if="c.kind === 'dist' && !c.empty" class="no-print view-switch" role="group" :aria-label="`Chart type for ${c.title}`">
												<button
													v-for="o in distViews" :key="o.v" type="button" class="view-btn"
													:class="viewOf(c) === o.v ? 'view-btn-on' : ''"
													:title="isDefault(c, o.v) ? `${o.label} (default). Double-click to clear` : `${o.label}. Double-click to set as default`"
													:aria-label="`${o.label}${isDefault(c, o.v) ? ' (default)' : ''}`"
													:aria-pressed="viewOf(c) === o.v"
													@click="setView(c, o.v)" @dblclick.prevent="toggleDefault(c, o)"
												>
													<component :is="o.icon" :size="14" />
													<span v-if="isDefault(c, o.v)" class="pin-dot" aria-hidden="true"></span>
												</button>
											</div>
											<span v-else-if="c.chip" class="chip">{{ c.chip }}</span>
										</header>

										<div class="px-5 pb-5">
											<p v-if="c.empty" class="py-6 text-center text-sm text-[#858891]">No recorded responses</p>

											<template v-else-if="c.kind === 'dist'">
												<!-- Bars -->
												<div v-if="viewOf(c) === 'bars'" :key="`${c.key}-bars`" class="view-swap">
													<div class="space-y-3">
														<div v-for="r in shownRows(c)" :key="r.name" class="flex items-center gap-3 text-xs">
															<span class="w-28 shrink-0 truncate text-[#555860]" :title="r.name">{{ r.name }}</span>
															<div class="track"><div class="bar-fill fill" :style="{ '--w': `${r.pct}%`, background: grad(c.color) }"></div></div>
															<strong class="w-20 text-right font-semibold tabular-nums">{{ r.count }} · {{ r.pct }}%</strong>
														</div>
													</div>
													<button v-if="c.rows.length > 8" type="button" class="no-print mt-4 inline-flex items-center gap-1.5 text-xs font-semibold text-[#A10E24] hover:underline" @click="expanded[c.key] = !expanded[c.key]">
														<ChevronDown :size="14" :class="expanded[c.key] ? 'rotate-180' : ''" /> {{ expanded[c.key] ? 'Show fewer' : `Show all ${c.rows.length}` }}
													</button>
												</div>

												<!-- Columns -->
												<div v-else-if="viewOf(c) === 'columns'" :key="`${c.key}-columns`" class="view-swap">
													<div class="col-grid flex h-44 items-end gap-2 px-1">
														<div v-for="r in c.rows.slice(0, 14)" :key="r.name" class="group flex h-full min-w-0 flex-1 flex-col items-center justify-end" :title="`${r.name}: ${r.count} (${r.pct}%)`">
															<span class="mb-1 text-[11px] font-semibold tabular-nums text-[#555860]">{{ r.count }}</span>
															<span class="col-bar w-full max-w-[44px] rounded-2xl transition group-hover:opacity-80" :style="{ '--h': `${Math.max(r.rel, 6)}%`, background: grad(c.color, 'v') }"></span>
														</div>
													</div>
													<div class="mt-2 flex gap-2 px-1">
														<span v-for="r in c.rows.slice(0, 14)" :key="r.name" class="min-w-0 flex-1 truncate text-center text-[11px] text-[#858891]" :title="r.name">{{ r.name }}</span>
													</div>
													<p v-if="c.rows.length > 14" class="mt-2 text-center text-[11px] text-[#A0A2A8]">Showing the first 14 of {{ c.rows.length }} categories</p>
												</div>

												<!-- Donut -->
												<div v-else-if="viewOf(c) === 'donut'" :key="`${c.key}-donut`" class="view-swap flex flex-col items-center gap-5 sm:flex-row">
													<div class="relative h-36 w-36 shrink-0">
														<svg viewBox="0 0 42 42" class="h-full w-full -rotate-90" role="img" :aria-label="c.title">
															<circle cx="21" cy="21" r="15.9155" fill="none" stroke="#ECEAE4" stroke-width="5" />
															<circle v-for="seg in segments(c)" :key="seg.name" cx="21" cy="21" r="15.9155" fill="none" :stroke="seg.color" stroke-width="5" :stroke-dasharray="`${seg.len} ${100 - seg.len}`" :stroke-dashoffset="-seg.start" class="donut-seg" :style="{ opacity: dim(c, seg.name) }"><title>{{ seg.name }}: {{ seg.count }} ({{ seg.pct }}%)</title></circle>
														</svg>
														<span class="absolute inset-0 flex flex-col items-center justify-center">
															<span class="text-xl font-semibold tabular-nums text-[#25272B]">{{ hot[c.key] ? hotRow(c)?.pct + '%' : c.total }}</span>
															<span class="max-w-[84px] truncate text-[11px] text-[#858891]">{{ hot[c.key] || 'total' }}</span>
														</span>
													</div>
													<div class="min-w-0 flex-1 space-y-1 self-stretch">
														<div v-for="r in c.grouped" :key="r.name" class="legend-row flex items-center justify-between gap-2 rounded-xl px-2 py-1 text-xs" @mouseenter="hot[c.key] = r.name" @mouseleave="hot[c.key] = ''">
															<span class="flex min-w-0 items-center gap-2"><i class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ background: r.color }"></i><span class="truncate text-[#555860]">{{ r.name }}</span></span>
															<strong class="shrink-0 font-semibold tabular-nums">{{ r.count }} · {{ r.pct }}%</strong>
														</div>
													</div>
												</div>

												<!-- Bubbles -->
												<div v-else-if="viewOf(c) === 'bubbles'" :key="`${c.key}-bubbles`" class="view-swap">
													<div class="flex min-h-[190px] flex-wrap items-center justify-center gap-x-1 gap-y-2 py-2">
														<div v-for="(r, i) in c.grouped" :key="r.name" class="bubble" :style="bubbleStyle(r, i)" :title="`${r.name}: ${r.count} (${r.pct}%)`">
															<strong class="font-semibold" :style="{ fontSize: `${bubbleSize(r) > 110 ? 24 : bubbleSize(r) > 80 ? 17 : 13}px` }">{{ r.pct }}%</strong>
															<span v-if="bubbleSize(r) >= 96" class="max-w-[80%] truncate text-[10px] opacity-80">{{ r.name }}</span>
														</div>
													</div>
													<div class="mt-2 flex flex-wrap justify-center gap-x-4 gap-y-1 text-[11px] text-[#858891]">
														<span v-for="r in c.grouped" :key="r.name" class="flex items-center gap-1.5"><i class="h-2 w-2 rounded-full" :style="{ background: r.color }"></i>{{ r.name }}</span>
													</div>
												</div>
											</template>

											<!-- Mean / median track -->
											<div v-else-if="c.kind === 'plot'" class="space-y-7">
												<div v-for="p in c.items" :key="p.name">
													<div class="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
														<span class="text-sm font-semibold text-[#33353A]">{{ p.name }} <span class="text-xs font-normal text-[#858891]">n = {{ p.n }}</span></span>
														<span class="flex items-center gap-4 text-xs text-[#555860]">
															<span class="flex items-center gap-1.5"><span class="h-2.5 w-2.5 rounded-full bg-[#C8102E]"></span>Mean <b class="font-semibold tabular-nums text-[#25272B]">{{ p.mean }}</b></span>
															<span class="flex items-center gap-1.5"><span class="h-2.5 w-2.5 rotate-45 bg-[#C9A227]"></span>Median <b class="font-semibold tabular-nums text-[#25272B]">{{ p.median }}</b></span>
															<span v-if="p.min !== null" class="text-[#858891]">Range {{ p.min }}–{{ p.max }}</span>
														</span>
													</div>
													<div class="relative mt-4 h-6">
														<div class="absolute inset-x-0 top-1/2 h-3 -translate-y-1/2 rounded-full bg-[#ECEAE4]"></div>
														<div v-if="p.min !== null" class="plot-range absolute top-1/2 h-3 -translate-y-1/2 rounded-full bg-[#F2C4CC]" :style="{ left: `${p.minPos}%`, width: `${Math.max(p.maxPos - p.minPos, 1)}%` }"></div>
														<span class="plot-dot absolute top-1/2 h-4 w-4 -translate-x-1/2 -translate-y-1/2 rotate-45 rounded-sm border-2 border-white bg-[#C9A227] shadow" :style="{ left: `${p.medianPos}%` }" :title="`Median ${p.median}`"></span>
														<span class="plot-dot absolute top-1/2 h-5 w-5 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white bg-[#C8102E] shadow" :style="{ left: `${p.meanPos}%` }" :title="`Mean ${p.mean}`"></span>
													</div>
													<div class="relative mt-1 h-4 text-[10px] tabular-nums text-[#A0A2A8]">
														<span v-for="t in p.ticks" :key="t.pos" class="absolute -translate-x-1/2" :style="{ left: `${t.pos}%` }">{{ t.label }}</span>
													</div>
												</div>
											</div>
										</div>

										<p v-if="c.kind === 'dist' && c.top" class="mx-3 mb-3 flex items-center gap-2 rounded-2xl bg-[#F4F5F7] px-4 py-2.5 text-xs text-[#555860]">
											<TrendingUp :size="13" class="shrink-0 text-[#A10E24]" /> Most common: <b class="truncate font-semibold text-[#25272B]">{{ c.top.name }}</b> · {{ c.top.pct }}%
										</p>
									</article>
								</div>
							</template>

						</template>
						</section>
					</template>
				</div>
			</template>
		</div>

		<!-- Default-set confirmation -->
		<Transition name="toast">
			<div v-if="toast" class="no-print fixed bottom-6 left-1/2 z-50 flex max-w-[calc(100vw-2rem)] -translate-x-1/2 items-center gap-2.5 rounded-full bg-[#25272B] py-2.5 pl-3 pr-5 text-sm text-white shadow-[0_12px_32px_-8px_rgba(27,27,31,0.5)]" role="status" aria-live="polite">
				<span class="flex h-6 w-6 shrink-0 items-center justify-center rounded-full" :class="toast.cleared ? 'bg-white/15' : 'bg-[#C8102E]'"><component :is="toast.cleared ? RotateCcw : Pin" :size="12" /></span>
				<span class="min-w-0">{{ toast.text }}</span>
			</div>
		</Transition>
		<ProgrammeDataExport v-if="exportOpen" @close="exportOpen = false" />
	</main>
</template>

<script setup>
import { call } from "frappe-ui"
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue"
import { useRoute } from "vue-router"
import { AlignLeft, ArrowLeftRight, BadgeCheck, BarChart3, Building2, ChevronDown, CircleDot, ClipboardCheck, ClipboardList, Download, HeartPulse, Hourglass, LayoutDashboard, Monitor, PieChart, Pin, Repeat, RotateCcw, SlidersHorizontal, Timer, TrendingUp, UserCheck, UserX, Users } from "lucide-vue-next"
import ProgrammeDataExport from "../components/ProgrammeDataExport.vue"
import ActionButton from "../components/ActionButton.vue"
import AnalysisFilters from "../components/AnalysisFilters.vue"

const route = useRoute()
const validSections = ["overview", "clients", "baseline", "sessions"]
const tab = computed(() => validSections.includes(route.query.section) ? route.query.section : "overview")
const exportOpen = ref(false)

// ---- Data loading, filters and per-tab cache ----
const analysis = reactive({ data: null, loading: false, error: null })
// Show data only once it belongs to the tab being viewed (the server echoes the tab back).
const ready = computed(() => !!analysis.data && analysis.data.tab === tab.value)

const FILTER_STORE_KEY = "krcti-analysis-filters"
function loadFilters() {
	const empty = Object.fromEntries(validSections.map((key) => [key, {}]))
	try {
		const parsed = JSON.parse(sessionStorage.getItem(FILTER_STORE_KEY) || "{}")
		if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return empty
		for (const key of validSections) if (parsed[key] && typeof parsed[key] === "object" && !Array.isArray(parsed[key])) empty[key] = parsed[key]
		return empty
	} catch {
		return empty
	}
}
function saveFilters() {
	try { sessionStorage.setItem(FILTER_STORE_KEY, JSON.stringify(filtersByTab)) } catch { /* storage unavailable */ }
}

const filtersByTab = reactive(loadFilters())
const filterOptions = ref({})
const filtersOpen = ref(false)
const tabFilters = computed(() => filtersByTab[tab.value] || {})
// Date range counts as one filter; each field counts once however many values it holds.
const activeCount = computed(() => {
	const f = tabFilters.value
	let n = f.date_from || f.date_to ? 1 : 0
	for (const [key, value] of Object.entries(f)) if (!key.startsWith("date_") && Array.isArray(value) && value.length) n++
	return n
})

const CACHE_MS = 5 * 60 * 1000
const cache = new Map()
let requestId = 0
const cacheKey = (t) => {
	const f = filtersByTab[t] || {}
	return `${t}|${JSON.stringify(Object.keys(f).sort().map((k) => [k, f[k]]))}`
}

async function load({ force = false } = {}) {
	const t = tab.value
	const key = cacheKey(t)
	const hit = cache.get(key)
	if (!force && hit && Date.now() - hit.at < CACHE_MS) {
		requestId++
		analysis.data = hit.data
		analysis.error = null
		analysis.loading = false
		return
	}
	const id = ++requestId
	analysis.loading = true
	analysis.error = null
	try {
		const data = await call("krcti_mhpss.api.oversight.programme_analysis", { tab: t, filters: JSON.stringify(filtersByTab[t] || {}) })
		if (id !== requestId) return // a newer request superseded this one
		cache.set(key, { at: Date.now(), data })
		analysis.data = data
	} catch (e) {
		if (id !== requestId) return
		analysis.error = e?.messages?.join?.(" ") || e?.message || "Could not load analytics."
	} finally {
		if (id === requestId) analysis.loading = false
	}
}
function applyFilters(next) {
	filtersByTab[tab.value] = next
	saveFilters()
	load()
}
const clearFilters = () => applyFilters({})

// Empty state: filters are active and the tab's own headline count is zero.
const noMatches = computed(() => {
	const d = analysis.data
	if (!ready.value || !activeCount.value || analysis.loading) return false
	if (tab.value === "clients") return !d.clients?.total
	if (tab.value === "baseline") return !d.baseline?.completed_baselines
	if (tab.value === "sessions") return !d.sessions?.completed_sessions
	return !d.clients?.total && !d.sessions?.completed_sessions
})

watch(tab, () => load())

const label = (value) => String(value).replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase())
const clientLabels = { gender: "Sex", study_program: "Study programme (category)", study_programme: "Study Programme", case_status: "Case status", disability_status: "Disability", refugee_status: "Refugee status", referral_source: "Referral source", institution_county: "Institution county", county_location: "Client county" }
const baselineLabels = { wellbeing_self_rating: "Wellbeing self-rating", stress_frequency: "Recent stress frequency", main_concerns: "Main concerns", support_availability: "Support availability", coping_ability: "Coping ability", coping_behaviour: "Coping behaviour", interest_in_support: "Interested in support", preferred_support_type: "Preferred support type", willingness_for_followup: "Willing to follow up", conflict_exposure: "Conflict/disaster exposure" }
const sessionLabels = { session_type: "Session type", mode_of_contact: "Mode of contact", urgency_level: "Urgency", needs_follow_up: "Follow-up needed" }

// ---- Chart switcher ----
// Click switches the view for this visit. Double-click pins it as that card's default (saved in this browser).
const distViews = [
	{ v: "bars", label: "Bars", icon: AlignLeft },
	{ v: "columns", label: "Columns", icon: BarChart3 },
	{ v: "donut", label: "Donut", icon: PieChart },
	{ v: "bubbles", label: "Bubbles", icon: CircleDot },
]

const STORE_KEY = "krcti-analysis-chart-defaults"
function loadDefaults() {
	try {
		const parsed = JSON.parse(localStorage.getItem(STORE_KEY) || "{}")
		return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : {}
	} catch {
		return {}
	}
}
function saveDefaults() {
	try { localStorage.setItem(STORE_KEY, JSON.stringify(defaults)) } catch { /* storage unavailable */ }
}

const views = reactive({})
const defaults = reactive(loadDefaults())
const expanded = reactive({})
const hot = reactive({})
const defaultCount = computed(() => Object.keys(defaults).length)

// A saved default only applies while it is still a valid view; otherwise the card falls back to bars.
const viewOf = (c) => {
	const chosen = views[c.key] || defaults[c.key]
	return distViews.some((o) => o.v === chosen) ? chosen : c.auto
}
const isDefault = (c, v) => defaults[c.key] === v
const setView = (c, v) => { views[c.key] = v }

const toast = ref(null)
let toastTimer = null
function notify(text, cleared = false) {
	toast.value = { text, cleared }
	clearTimeout(toastTimer)
	toastTimer = setTimeout(() => { toast.value = null }, 2600)
}
function toggleDefault(c, option) {
	views[c.key] = option.v
	if (defaults[c.key] === option.v) {
		delete defaults[c.key]
		notify(`Default cleared for “${c.title}”`, true)
	} else {
		defaults[c.key] = option.v
		notify(`${option.label} is now the default for “${c.title}”`)
	}
	saveDefaults()
}
function resetDefaults() {
	for (const key of Object.keys(defaults)) delete defaults[key]
	for (const key of Object.keys(views)) delete views[key]
	saveDefaults()
	notify("All chart defaults reset", true)
}
onBeforeUnmount(() => clearTimeout(toastTimer))

const shownRows = (c) => (expanded[c.key] ? c.rows : c.rows.slice(0, 8))
const hotRow = (c) => c.grouped.find((r) => r.name === hot[c.key])
const dim = (c, name) => (hot[c.key] && hot[c.key] !== name ? 0.25 : 1)

// ---- Helpers ----
const PALETTE = ["#C8102E", "#2F6F8F", "#C9A227", "#6B6A66", "#146C3A", "#7A3FB5", "#9A9CA3"]
const OTHER = "#B9BBC1"
// KPI icon tints (same pairs as the dashboard headline tiles)
const TONE = {
	red: "bg-[#FCE8EB] text-[#B30F2A]",
	amber: "bg-[#FFF4D9] text-[#A87814]",
	gray: "bg-[#E4E6EA] text-[#3A3F47]",
	green: "bg-[#EAF5EE] text-[#26834B]",
	blue: "bg-[#E6F0F5] text-[#2F6F8F]",
}
// Soft fade used for bars and capsules ("h" = left→right, "v" = bottom→top)
const grad = (color, dir = "h") => `linear-gradient(${dir === "v" ? "0deg" : "90deg"}, ${color}, ${color}AA)`
const bubbleSize = (r) => Math.min(150, Math.round(58 + Math.sqrt(r.share) * 9))
const bubbleStyle = (r, i) => {
	const size = bubbleSize(r)
	return { width: `${size}px`, height: `${size}px`, marginLeft: i ? "-10px" : "0", zIndex: 10 - i, background: `radial-gradient(circle at 30% 25%, ${r.color}66, ${r.color})`, color: "#fff" }
}
const YES_NO_DISTRIBUTIONS = new Set([
	"disability_status", "refugee_status", "interest_in_support", "willingness_for_followup",
	"needs_follow_up", "followup_new_issues_present", "followup_new_presenting_issues", "followup_evident_changes_present",
])
const pretty = (name, field) => YES_NO_DISTRIBUTIONS.has(field) && name === "1" ? "Yes" : YES_NO_DISTRIBUTIONS.has(field) && name === "0" ? "No" : name
const pct = (n, d) => (d ? Math.min(100, Math.round((n / d) * 100)) : 0)
const val = (v) => (v === null || v === undefined ? "—" : v)
const has = (v) => v !== null && v !== undefined

function distribution(key, title, counts, extra = {}) {
	const entries = Object.entries(counts || {}).filter(([, n]) => n > 0)
	const total = entries.reduce((sum, [, n]) => sum + n, 0)
	if (!total) return { kind: "dist", key, title, empty: true, ...extra }
	const numeric = entries.length > 2 && entries.every(([name]) => name.trim() !== "" && !Number.isNaN(Number(name)))
	if (numeric) entries.sort((a, b) => Number(a[0]) - Number(b[0]))
	else if (!extra.ordered) entries.sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
	const max = Math.max(...entries.map(([, n]) => n))
	const rows = entries.map(([name, count], i) => ({ name: pretty(name, key.replace(/^(client|baseline|session)-/, "")), count, share: (count / total) * 100, pct: Math.round((count / total) * 100), rel: Math.round((count / max) * 100), color: i < 7 ? PALETTE[i] : OTHER }))

	const byCount = [...rows].sort((a, b) => b.count - a.count)
	const grouped = byCount.slice(0, 6).map((r, i) => ({ ...r, color: PALETTE[i] }))
	if (byCount.length > 6) {
		const rest = byCount.slice(6)
		const count = rest.reduce((s, r) => s + r.count, 0)
		grouped.push({ name: `Other (${rest.length})`, count, share: (count / total) * 100, pct: Math.round((count / total) * 100), rel: 0, color: OTHER })
	}

	return { kind: "dist", key, title, rows, grouped, total, top: byCount[0], auto: "bars", ...extra }
}
function segments(card) {
	let start = 0
	return card.grouped.map((r) => {
		const len = Math.max(r.share - 0.6, 0.3)
		const seg = { ...r, start, len }
		start += r.share
		return seg
	})
}

// Mean / median track
function niceCeil(v) {
	const step = v <= 10 ? 1 : v <= 50 ? 5 : 10
	return Math.max(step, Math.ceil(v / step) * step)
}
function plot(name, o) {
	if (!o || !has(o.mean)) return null
	const top = Math.max(o.max ?? 0, o.mean, o.median ?? 0)
	const scale = niceCeil(top * 1.1)
	const pos = (v) => Math.min(100, Math.max(0, (v / scale) * 100))
	return {
		name, n: o.n ?? 0, mean: o.mean, median: val(o.median), min: has(o.min) ? o.min : null, max: has(o.max) ? o.max : null,
		meanPos: pos(o.mean), medianPos: pos(o.median ?? o.mean), minPos: pos(o.min ?? 0), maxPos: pos(o.max ?? 0),
		ticks: [0, 0.25, 0.5, 0.75, 1].map((f) => ({ pos: f * 100, label: Math.round(scale * f * 10) / 10 })),
	}
}

// Client chart grouping (matches the A/B/C section style used on the Baseline tab)
const clientGroupDefs = [
	{ title: "A. Demographics", color: "#C8102E", keys: ["age-plot", "age-bands", "client-gender", "client-disability_status", "client-refugee_status"] },
	{ title: "B. Education and location", color: "#2F6F8F", keys: ["client-study_program", "client-study_programme", "client-institution_county", "client-county_location"] },
	{ title: "C. Case management", color: "#C9A227", keys: ["assignment", "client-case_status", "client-referral_source"] },
]
const OTHER_GROUP = { title: "D. Other", color: "#6B6A66" }

// ---- Data model ----
const model = computed(() => {
	const d = analysis.data
	if (!d) return null
	const c = d.clients || {}
	const b = d.baseline || {}
	const s = d.sessions || {}
	const age = c.age || {}
	const dep = b.dependants || {}
	const dur = s.duration_minutes || {}
	const done = s.completed_sessions || 0

	const map = {}
	const reg = (card) => { map[card.key] = card; return card }

	// Clients
	const clientCards = [
		...(plot("Client age", age) ? [{ kind: "plot", key: "age-plot", title: "Client age", subtitle: "Mean, median and range in years", chip: "Mean vs median", items: [plot("Age (years)", age)] }] : []),
		reg(distribution("age-bands", "Age bands", c.age_bands, { ordered: true, subtitle: "Clients by age group" })),
		reg(distribution("assignment", "Counsellor assignment", { Assigned: c.assigned || 0, Unassigned: c.unassigned || 0 }, { subtitle: "Assigned vs unassigned" })),
		...Object.entries(c.distributions || {}).map(([f, counts]) => reg(distribution(`client-${f}`, clientLabels[f] || label(f), counts))),
	]
	const known = new Set(clientGroupDefs.flatMap((g) => g.keys))
	const clientGroups = [
		...clientGroupDefs.map((g) => ({ title: g.title, color: g.color, cards: g.keys.map((k) => clientCards.find((card) => card.key === k)).filter(Boolean) })),
		{ ...OTHER_GROUP, cards: clientCards.filter((card) => !known.has(card.key)) },
	].filter((g) => g.cards.length).map((g) => ({ ...g, cards: g.cards.map((card) => ({ ...card, color: g.color })) }))

	// Baseline and session distributions feed the overview insights and "at a glance" splits only
	Object.entries(b.distributions || {}).forEach(([f, counts]) => reg(distribution(`baseline-${f}`, baselineLabels[f] || label(f), counts)))
	Object.entries(s.distributions || {}).forEach(([f, counts]) => reg(distribution(`session-${f}`, sessionLabels[f] || label(f), counts)))

	const completionCount = Object.keys(s.form_completion || {}).length
	const avgCompletion = completionCount ? Math.round(Object.values(s.form_completion).reduce((t, n) => t + pct(n, done), 0) / completionCount) : 0

	// Overview
	const overviewKpis = [
		{ value: val(c.total), label: "Registered clients", icon: Users, tone: TONE.red, hint: "Programme total" },
		{ value: val(c.assigned), label: "With a counsellor", icon: UserCheck, tone: TONE.blue, hint: `${pct(c.assigned, c.total)}% of registered clients` },
		{ value: val(b.verified_clients), label: "Verified baselines", icon: BadgeCheck, tone: TONE.amber, hint: `${pct(b.verified_clients, c.total)}% of registered clients` },
		{ value: val(s.clients_served), label: "Clients served", icon: HeartPulse, tone: TONE.red, hint: `${pct(s.clients_served, c.total)}% of registered clients` },
		{ value: val(s.completed_sessions), label: "Completed sessions", icon: ClipboardCheck, tone: TONE.green, hint: "Across all clients" },
	]
	const steps = [
		{ name: "Registered clients", value: c.total || 0 },
		{ name: "Verified baseline", value: b.verified_clients || 0 },
		{ name: "Counsellor assigned", value: c.assigned || 0 },
		{ name: "Received sessions", value: s.clients_served || 0 },
	]
	const pipeline = steps.map((st) => ({ ...st, pct: pct(st.value, steps[0].value) }))
	const coverage = [
		{ name: "Counsellor assignment", pct: pct(c.assigned, c.total), detail: `${c.assigned ?? 0} of ${c.total ?? 0} clients have a counsellor` },
		{ name: "Baseline coverage", pct: pct(b.verified_clients, c.total), detail: `${b.verified_clients ?? 0} verified, consented baselines` },
		{ name: "Service reach", pct: pct(s.clients_served, c.total), detail: `${s.clients_served ?? 0} clients received a session` },
		{ name: "Form completion", pct: avgCompletion, detail: "Average share of session fields filled" },
	]

	const lead = (key, text) => {
		const card = map[key]
		return card?.top ? `${text}: ${card.top.name} leads at ${card.top.pct}%.` : null
	}
	const insights = [
		`${pct(c.assigned, c.total)}% of clients have an assigned counsellor${c.unassigned ? `, with ${c.unassigned} still waiting.` : "."}`,
		has(age.median) ? `Median client age is ${age.median}${has(age.min) ? `, ranging from ${age.min} to ${age.max}` : ""}.` : null,
		lead("client-gender", "Sex"),
		lead("client-referral_source", "Referral source"),
		lead("baseline-stress_frequency", "Recent stress"),
		lead("session-mode_of_contact", "Mode of contact"),
		has(dur.mean) ? `Sessions average ${dur.mean} minutes (median ${val(dur.median)}).` : null,
	].filter(Boolean).slice(0, 7)

	const glance = ["client-case_status", "client-gender", "baseline-stress_frequency", "session-mode_of_contact", "session-urgency_level", "client-disability_status"]
		.map((k) => map[k]).filter((x) => x && !x.empty).slice(0, 3)

	const averageCards = [
		{ key: "ov-age", title: "Client age", subtitle: "Mean and median in years", item: plot("Age (years)", age) },
		{ key: "ov-dep", title: "Dependants", subtitle: "Mean and median per client", item: plot("Dependants per client", dep) },
		{ key: "ov-dur", title: "Session duration", subtitle: "Mean and median in minutes", item: plot("Duration (minutes)", dur) },
	].filter((card) => card.item).map(({ item, ...card }) => ({ kind: "plot", chip: "Mean vs median", color: "#C8102E", items: [item], ...card }))
	const overviewGroups = averageCards.length ? [{ title: "C. Averages", color: "#C8102E", cards: averageCards }] : []

	const clientKpis = [
		{ value: val(c.total), label: "Total clients", icon: Users, tone: TONE.red, hint: "Registered in programme" },
		{ value: val(c.assigned), label: "Assigned counsellor", icon: UserCheck, tone: TONE.blue, hint: `${pct(c.assigned, c.total)}% of clients` },
		{ value: val(c.unassigned), label: "Unassigned", icon: UserX, tone: TONE.amber, hint: "Awaiting a counsellor" },
		{ value: val(age.mean), label: "Mean age (years)", icon: Hourglass, tone: TONE.gray, hint: `n = ${age.n ?? 0}` },
		{ value: val(age.median), label: "Median age (years)", icon: Hourglass, tone: TONE.gray, hint: `n = ${age.n ?? 0}` },
		{ value: has(age.min) ? `${age.min}–${age.max}` : "—", label: "Age range", icon: ArrowLeftRight, tone: TONE.green, hint: `n = ${age.n ?? 0}` },
	]

	const sections = [
		{ key: "overview", short: "Overview", title: "Overview", icon: LayoutDashboard, subtitle: "The whole programme on one page", badge: `${c.total ?? 0} clients · ${done} sessions` },
		{ key: "clients", short: "Clients", title: "Clients", icon: Users, subtitle: "Profile, demographics and assignment", badge: `${c.total ?? 0} total` },
		{ key: "baseline", short: "Baseline", title: "Baseline", icon: HeartPulse, subtitle: "Latest verified, consented baseline per client", badge: `${b.verified_clients ?? 0} latest verified responses` },
		{
			key: "sessions", short: "Sessions", title: "Sessions", icon: ClipboardCheck, subtitle: "Completed session records", badge: `${done} completed · ${s.clients_served ?? 0} clients`,
		},
	]
	return { sections, overviewKpis, pipeline, coverage, insights, glance, clientKpis, clientGroups, overviewGroups }
})

const sections = computed(() => model.value?.sections || [])
const overviewKpis = computed(() => model.value?.overviewKpis || [])
const pipeline = computed(() => model.value?.pipeline || [])
const coverage = computed(() => model.value?.coverage || [])
const insights = computed(() => model.value?.insights || [])
const glance = computed(() => model.value?.glance || [])
const clientKpis = computed(() => model.value?.clientKpis || [])

const activeSection = computed(() => sections.value.find((s) => s.key === tab.value))
const groupsFor = (s) => (s.key === "clients" ? model.value?.clientGroups || [] : s.key === "overview" ? model.value?.overviewGroups || [] : [])

// ---- Baseline ----
const baselineGroups = [
	{ key: "profile", title: "A. Profile", color: "#C8102E" },
	{ key: "family", title: "B. Family background", color: "#2F6F8F" },
	{ key: "wellbeing", title: "C. Wellbeing", color: "#C9A227" },
	{ key: "support", title: "D. Support and coping", color: "#2F6F8F" },
]
const selectedBaselineScholar = ref(null)
const baselineScholars = computed(() => analysis.data?.baseline?.scholars || [])
const baselineCharts = computed(() => {
	const rows = baselineScholars.value
	const total = rows.length
	const yes = (value) => value === true || value === 1 || value === "1" || String(value).toLowerCase() === "yes"
	const valuesFor = (row, field, multiple = false) => {
		const value = row[field]
		if (value === undefined || value === null || value === "") return []
		if (multiple) {
			if (Array.isArray(value)) return value.map((item) => String(item).trim()).filter(Boolean)
			try { const parsed = JSON.parse(value); if (Array.isArray(parsed)) return parsed.map((item) => String(item).trim()).filter(Boolean) } catch {}
			return String(value).split(/[,;\n]+/).map((item) => item.trim()).filter(Boolean)
		}
		if (["disability_status", "refugee_status", "has_children", "family_abandonment_neglect", "domestic_abuse_victim", "interest_in_support", "willingness_for_followup"].includes(field)) return [yes(value) ? "Yes" : "No"]
		return [String(value).trim()]
	}
	const chart = (title, field, { multiple = false, map = (v) => v, order = null } = {}) => {
		const counts = {}
		for (const row of rows) for (const value of valuesFor(row, field, multiple)) {
			const name = map(value)
			counts[name] = (counts[name] || 0) + 1
		}
		let entries = Object.entries(counts)
		if (order) entries.sort(([a], [b]) => order.indexOf(a) - order.indexOf(b))
		else entries.sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
		return { title, rows: entries.map(([name, count]) => ({ name, count, pct: total ? Math.round(count * 100 / total) : 0 })) }
	}
	const ageBand = (row) => {
		const age = Number(row.age)
		return !Number.isFinite(age) ? "" : age <= 20 ? "18–20" : age <= 24 ? "21–24" : age <= 29 ? "25–29" : "30+"
	}
	const dependantsBand = (value) => {
		const count = Number(value)
		if (!Number.isFinite(count) || count < 0) return ""
		return count === 0 ? "0" : count <= 2 ? "1–2" : count <= 5 ? "3–5" : "6+"
	}
	const ageChart = { title: "Age band", rows: Object.entries(rows.reduce((acc, row) => { const band = ageBand(row); if (band) acc[band] = (acc[band] || 0) + 1; return acc }, {})).sort(([a], [b]) => ["18–20", "21–24", "25–29", "30+"].indexOf(a) - ["18–20", "21–24", "25–29", "30+"].indexOf(b)).map(([name, count]) => ({ name, count, pct: total ? Math.round(count * 100 / total) : 0 })) }
	return {
		profile: [chart("Cohort", "cohort"), ageChart, chart("Gender", "gender"), chart("Institution", "institution"), chart("Programme", "course_programme"), chart("Level of study", "year_of_study", { map: (value) => /^year\s/i.test(value) ? value : `Year ${value}` })],
		family: [{ title: "Vulnerability indicators (% Yes)", rows: [
			...[["Has children", "has_children"], ["Abandoned or neglected", "family_abandonment_neglect"], ["Domestic abuse victim", "domestic_abuse_victim"], ["Conflict or disaster exposure", "conflict_exposure"], ["Has a disability", "disability_status"], ["Refugee status", "refugee_status"]].map(([name, field]) => {
				const yesCount = rows.filter((row) => yes(row[field]) || row[field] === "Yes").length
				return { name, count: yesCount, pct: total ? Math.round(yesCount * 100 / total) : 0 }
			}),
		]}, chart("Family status", "family_status"), chart("Number of dependants", "dependants", { map: dependantsBand, order: ["0", "1–2", "3–5", "6+"] })],
		wellbeing: [chart("Self-rated wellbeing", "wellbeing_self_rating", { order: ["Very good", "Good", "Fair", "Poor", "Very poor"] }), chart("Stress, anxiety or low mood (past two weeks)", "stress_frequency", { order: ["Never", "Sometimes", "Often", "Almost always"] }), chart("Main current concerns", "main_concerns", { multiple: true })],
		support: [chart("Someone to rely on", "support_availability"), chart("Ability to cope with stress", "coping_ability"), chart("Interested in MHPSS", "interest_in_support"), chart("Support type most helpful", "preferred_support_type", { multiple: true }), chart("Willing to join follow-up", "willingness_for_followup"), chart("Usual response to stress", "coping_behaviour")],
	}
})
const baselineKpis = computed(() => {
	const rows = baselineScholars.value
	const clients = analysis.data?.clients?.total ?? 0
	const completedBaselines = analysis.data?.baseline?.completed_baselines ?? 0
	const verifiedBaselines = analysis.data?.baseline?.verified_clients ?? 0
	const ages = rows.map((row) => Number(row.age)).filter(Number.isFinite)
	return [
		{ value: clients, label: "Total number of clients", icon: Users, tone: TONE.red, hint: "Registered in programme" },
		{ value: completedBaselines, label: "Completed baselines", icon: ClipboardList, tone: TONE.amber, hint: `${pct(completedBaselines, clients)}% of clients` },
		{ value: verifiedBaselines, label: "Verified baselines", icon: BadgeCheck, tone: TONE.green, hint: `${pct(verifiedBaselines, clients)}% of clients` },
		{ value: ages.length ? (ages.reduce((sum, age) => sum + age, 0) / ages.length).toFixed(1) : "—", label: "Mean age (years)", icon: Hourglass, tone: TONE.gray, hint: "Verified baseline scholars" },
		{ value: new Set(rows.map((row) => row.assigned_counsellor).filter(Boolean)).size, label: "Assigned counsellors", icon: UserCheck, tone: TONE.blue, hint: "Verified baseline scholars" },
		{ value: new Set(rows.map((row) => row.institution).filter(Boolean)).size, label: "Institutions", icon: Building2, tone: TONE.red, hint: "Verified baseline scholars" },
	]
})
const selectedScholarGroups = computed(() => {
	const row = selectedBaselineScholar.value
	if (!row) return []
	const yesNo = (value) => value === true || value === 1 || value === "1" ? "Yes" : value === false || value === 0 || value === "0" ? "No" : value
	const value = (v) => Array.isArray(v) ? v.join(", ") : v
	return [
		{ title: "A. Profile", rows: [["Cohort", row.cohort], ["Age", row.age], ["Gender", row.gender], ["Institution", row.institution], ["Programme", row.course_programme || row.study_programme || row.study_program], ["Level of study", row.year_of_study], ["Counsellor", row.assigned_counsellor]].map(([label, v]) => ({ label, value: v || "Not recorded" })) },
		{ title: "B. Family background", rows: [["What is your current marital status?", row.marital_status], ["Do you have a child or children?", row.has_children], ["How many children do you have?", row.number_of_children], ["Family status", row.family_status], ["Have you been abandoned or neglected by your family?", row.family_abandonment_neglect], ["Have you been a victim of domestic abuse?", row.domestic_abuse_victim], ["How many people depend on you for financial or other support?", row.dependants], ["Have you been affected by conflict or a disaster?", row.conflict_exposure], ["Disability status", row.disability_status], ["Refugee status", row.refugee_status]].filter(([, v]) => v !== undefined && v !== null && v !== "").map(([label, v]) => ({ label, value: yesNo(value(v)) })) },
		{ title: "C. Wellbeing", rows: [["How would you rate your current emotional and psychological wellbeing?", row.wellbeing_self_rating], ["In the past two weeks, how often have you experienced significant stress, anxiety, low mood, or difficulty concentrating?", row.stress_frequency], ["What are your main current concerns?", row.main_concerns], ["What are your main goals, dreams, or plans for your future?", row.future_goals]].filter(([, v]) => v !== undefined && v !== null && v !== "").map(([label, v]) => ({ label, value: value(v) })) },
		{ title: "D. Support and coping", rows: [["Do you have someone you can rely on when facing challenges?", row.support_availability], ["How would you rate your ability to cope with stress?", row.coping_ability], ["When you feel stressed or upset, which best describes how you usually cope?", row.coping_behaviour], ["Would you be interested in receiving MHPSS support during the programme?", row.interest_in_support], ["What type of support would be most helpful to you?", row.preferred_support_type], ["Would you be willing to take part in voluntary follow-up during the programme?", row.willingness_for_followup], ["Is there anything else you would like the MHPSS team to know about your wellbeing or support needs?", row.additional_support_needs]].filter(([, v]) => v !== undefined && v !== null && v !== "").map(([label, v]) => ({ label, value: yesNo(value(v)) })) },
	].filter((group) => group.rows.length)
})

// ---- Sessions ----
const sessionsData = computed(() => analysis.data?.sessions || {})
const done = computed(() => sessionsData.value.completed_sessions || 0)
const monthRows = computed(() => Object.entries(sessionsData.value.by_month || {}).sort(([a], [b]) => a.localeCompare(b)).map(([key, count]) => ({ key, count, label: new Date(`${key}-01T00:00:00`).toLocaleDateString(undefined, { month: "short" }) })))

// Smooth two-line chart: monthly (red) and cumulative (gold), each on its own scale
const activeMonth = ref(null)
const monthChart = computed(() => {
	const rows = monthRows.value
	if (!rows.length) return null
	const W = 600, H = 200, padX = 16, padTop = 56, padBottom = 14
	const maxM = Math.max(1, ...rows.map((r) => r.count))
	let running = 0
	const withCum = rows.map((r) => ({ ...r, cum: (running += r.count) }))
	const maxC = Math.max(1, running)
	const x = (i) => (rows.length === 1 ? W / 2 : padX + (i * (W - 2 * padX)) / (rows.length - 1))
	const y = (v, max) => H - padBottom - (v / max) * (H - padTop - padBottom)
	const pts = withCum.map((r, i) => {
		const px = x(i), py = y(r.count, maxM), pc = y(r.cum, maxC)
		return { ...r, x: px, y: py, yc: pc, xp: (px / W) * 100, yp: (py / H) * 100, ycp: (pc / H) * 100 }
	})
	const smooth = (list, key) => list.reduce((d, p, i, a) => i === 0 ? `M${p.x},${p[key]}` : `${d} C${(a[i - 1].x + p.x) / 2},${a[i - 1][key]} ${(a[i - 1].x + p.x) / 2},${p[key]} ${p.x},${p[key]}`, "")
	const line = smooth(pts, "y")
	const cumLine = smooth(pts, "yc")
	const area = `${line} L${pts[pts.length - 1].x},${H} L${pts[0].x},${H} Z`
	const peak = pts.reduce((best, p, i) => (p.count > pts[best].count ? i : best), 0)
	return { pts, line, cumLine, area, peak }
})
const activeIdx = computed(() => {
	const n = monthChart.value?.pts.length || 0
	return activeMonth.value !== null && activeMonth.value < n ? activeMonth.value : monthChart.value?.peak ?? 0
})

const frequencyOrder = ["1 session", "2 sessions", "3 sessions", "4 sessions", "5+ sessions"]
const frequencyRows = computed(() => frequencyOrder.map((label) => ({ label, count: sessionsData.value.scholar_frequency?.[label] || 0 })).filter((row) => row.count))
const maxFrequency = computed(() => Math.max(1, ...frequencyRows.value.map((row) => row.count)))
const GENDER_CLASSES = ["bg-[#C8102E]", "bg-[#2F6F8F]", "bg-[#C9A227]", "bg-[#146C3A]", "bg-[#7A3FB5]", "bg-[#6B6A66]"]
const GENDER_HEX = ["#C8102E", "#2F6F8F", "#C9A227", "#146C3A", "#7A3FB5", "#6B6A66"]
const sessionGenderRows = computed(() => Object.entries(sessionsData.value.by_gender || {}).map(([name, count]) => ({ name, count })).sort((a, b) => b.count - a.count).map((row, index) => ({ ...row, color: GENDER_CLASSES[index % 6] })))
const sessionGenderTotal = computed(() => sessionGenderRows.value.reduce((sum, row) => sum + row.count, 0))
const sessionGenderPie = computed(() => {
	let start = 0
	const stops = sessionGenderRows.value.map((row, index) => {
		const end = start + (row.count / sessionGenderTotal.value) * 100
		const stop = `${GENDER_HEX[index % 6]} ${start}% ${end}%`
		start = end
		return stop
	})
	return `conic-gradient(${stops.join(", ")})`
})
const sessionBarGroups = computed(() => {
	const d = sessionsData.value
	const rows = (counts) => Object.entries(counts || {}).map(([name, count]) => ({ name, count })).sort((a, b) => b.count - a.count)
	const college = rows(d.by_institution)
	return [
		{ title: "Sessions per college", rows: college, total: Math.max(1, college.reduce((sum, row) => sum + row.count, 0)) },
	]
})
const modeRows = computed(() => {
	const modes = sessionsData.value.by_mode || {}
	const grouped = { "In person": 0, Virtual: 0 }
	for (const [name, count] of Object.entries(modes)) {
		if (/physical|in person|face.to.face|school campaign/i.test(name)) grouped["In person"] += count
		else grouped.Virtual += count
	}
	return [
		{ name: "Virtual", count: grouped.Virtual, color: "bg-[#2F6F8F]" },
		{ name: "In person", count: grouped["In person"], color: "bg-[#C8102E]" },
	].filter((row) => row.count)
})
const counsellorRows = computed(() => sessionsData.value.by_counsellor || [])
const scholarSessionRows = computed(() => sessionsData.value.by_scholar || [])
const maxCounsellorClients = computed(() => Math.max(1, ...counsellorRows.value.map((row) => row.clients)))
const maxCounsellorSessions = computed(() => Math.max(1, ...counsellorRows.value.map((row) => row.sessions || 0)))
const avgCasesPerCounsellor = computed(() => {
	const rows = counsellorRows.value
	return rows.length ? (rows.reduce((sum, row) => sum + (row.clients || 0), 0) / rows.length).toFixed(1) : "0.0"
})
const initials = (name) => String(name || "?").trim().split(/\s+/).slice(0, 2).map((part) => part[0]?.toUpperCase() || "").join("")
const observationLabels = {
	urgency_level: "Urgency of the intervention",
	followup_evident_changes_present: "Any evident changes?",
	needs_follow_up: "Is a follow-up session needed?",
}
const observationRows = computed(() => Object.entries(sessionsData.value.observation_summary || {}).map(([field, summary]) => ({ field, label: observationLabels[field] || label(field), responses: summary.responses || 0, percentages: summary.percentages || {} })))
const observationColor = (answer) => ({ Low: "bg-[#2F6F8F]", Medium: "bg-[#C9A227]", Moderate: "bg-[#C9A227]", High: "bg-[#C8102E]", Yes: "bg-[#2F6F8F]", No: "bg-[#C8102E]" })[answer] || "bg-[#6B6A66]"
const virtualTotal = computed(() => modeRows.value.find((row) => row.name === "Virtual")?.count || 0)
const sessionKpis = computed(() => {
	const s = sessionsData.value
	const dur = s.duration_minutes || {}
	const total = s.completed_sessions || 0
	const scholars = s.clients_served || 0
	return [
		{ value: total, label: "Total sessions", icon: ClipboardCheck, tone: TONE.green, hint: "Completed records" },
		{ value: s.followup_sessions || 0, label: "Follow-up sessions", icon: Repeat, tone: TONE.amber, hint: "Completed follow-up records" },
		{ value: scholars, label: "Scholars supported", icon: Users, tone: TONE.red, hint: "Received at least one session" },
		{ value: scholars ? (total / scholars).toFixed(1) : "0.0", label: "Avg sessions per scholar", icon: Repeat, tone: TONE.amber, hint: "Sessions ÷ scholars" },
		{ value: `${pct(virtualTotal.value, total)}%`, label: "Virtual sessions", icon: Monitor, tone: TONE.blue, hint: `${virtualTotal.value} of ${total} sessions` },
		{ value: val(dur.mean), label: "Mean duration (min)", icon: Timer, tone: TONE.gray, hint: "Per completed session" },
		{ value: val(dur.median), label: "Median duration (min)", icon: Timer, tone: TONE.gray, hint: "Per completed session" },
	]
})

onMounted(() => {
	load()
	// Dropdown values come from unfiltered data, so options never disappear as you filter.
	call("krcti_mhpss.api.oversight.programme_analysis_filter_options").then((options) => { filterOptions.value = options || {} }).catch(() => {})
})
</script>

<style scoped>
/* ---- Cards (same 16/20 spacing rhythm as the rest of the app) ---- */
.card-soft, .viz-card, .kpi { background: #fff; border: 1px solid #E4E6EA; border-radius: 12px; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.03); }
.viz-card { overflow: hidden; transition: box-shadow 0.2s, transform 0.2s; }
.viz-card:hover { box-shadow: 0 4px 14px -6px rgba(20, 25, 35, 0.12); }
.card-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; padding: 16px 20px 12px; }
/* ---- KPI tiles (mirror the dashboard headline tiles) ---- */
.kpi { display: flex; min-width: 0; flex-direction: column; padding: 20px; }
/* Header is pinned to the icon height so values line up even when a label wraps to two lines */
.kpi-head { display: flex; min-height: 40px; align-items: flex-start; justify-content: space-between; gap: 12px; }
.kpi-label { min-width: 0; font-size: 14px; font-weight: 500; line-height: 20px; color: #737780; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.kpi-icon { display: flex; height: 40px; width: 40px; flex-shrink: 0; align-items: center; justify-content: center; border-radius: 12px; }
.kpi-value { display: block; margin-top: 16px; font-size: 30px; font-weight: 600; line-height: 1; letter-spacing: -0.025em; color: #25272B; font-variant-numeric: tabular-nums; }
.kpi-hint { display: block; margin-top: 12px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 12px; font-weight: 500; line-height: 16px; color: #858891; }
.sec-label { margin: 24px 0 10px; color: #737780; font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; }
.chip { display: inline-flex; flex-shrink: 0; align-items: center; gap: 6px; border-radius: 999px; background: #FCE8EB; padding: 5px 12px; font-size: 11px; font-weight: 600; color: #A10E24; }
.chip-lg { background: #fff; color: #62656D; font-size: 12px; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.06); }

/* ---- Buttons / nav ---- */
.btn { display: inline-flex; min-height: 42px; align-items: center; justify-content: center; gap: 8px; border: 1px solid transparent; border-radius: 8px; padding: 10px 16px; font-size: 14px; font-weight: 600; line-height: 20px; white-space: nowrap; transition: background 0.15s, border-color 0.15s, color 0.15s; }
.btn:focus-visible, .sidebar-link:focus-visible, .view-btn:focus-visible { outline: 2px solid rgba(200, 16, 46, 0.7); outline-offset: 2px; }
.btn-secondary { background: #fff; color: #33353A; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.08); }
.btn-secondary:hover { color: #A10E24; }
.btn-primary { background: #c8102e; color: #fff; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.12); }
.btn-primary:hover { background: #a10e24; }
.count-pill { display: inline-flex; min-width: 20px; height: 20px; align-items: center; justify-content: center; border-radius: 999px; background: #FCE8EB; padding: 0 6px; font-size: 11px; font-weight: 700; color: #A10E24; }

/* ---- Bars / tracks ---- */
.track { height: 12px; flex: 1; overflow: hidden; border-radius: 999px; background: #ECEAE4; }
.fill { height: 100%; border-radius: 999px; }
.row-hover { transition: background 0.15s; }
.row-hover:hover, .row-hover:focus-visible { background: #F4F5F7; outline: none; }

/* ---- Chart type switcher ---- */
.view-switch { display: inline-flex; flex-shrink: 0; user-select: none; border-radius: 999px; background: #F4F5F7; padding: 3px; }
.view-btn { position: relative; display: flex; height: 28px; width: 30px; align-items: center; justify-content: center; border-radius: 999px; color: #737780; transition: background 0.15s, color 0.15s; }
.view-btn:hover { color: #25272B; }
.view-btn-on { background: #fff; color: #A10E24; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.15); }
.pin-dot { position: absolute; top: 3px; right: 3px; height: 6px; width: 6px; border-radius: 999px; background: #C8102E; box-shadow: 0 0 0 1.5px #F4F5F7; }
.view-btn-on .pin-dot { box-shadow: 0 0 0 1.5px #fff; }

.legend-row { transition: background 0.15s; }
.legend-row:hover { background: #F4F5F7; }
.col-grid { background-image: linear-gradient(to top, #ECEDEF 1px, transparent 1px); background-size: 100% 25%; border-bottom: 1px solid #ECEDEF; }

/* ---- Pipeline capsules: fill height equals the true percentage ---- */
.capsule { position: relative; display: flex; min-width: 0; flex: 1; flex-direction: column; justify-content: flex-end; overflow: hidden; border-radius: 22px; background: #F4F5F7 repeating-linear-gradient(135deg, transparent 0 5px, rgba(200, 16, 46, 0.10) 5px 6px); }
.capsule-fill { position: relative; height: var(--h); min-height: var(--min, 0); border-radius: 22px; box-shadow: 0 -6px 16px -8px rgba(200, 16, 46, 0.6); animation: grow-y 0.8s cubic-bezier(0.22, 1, 0.36, 1) both; }
.capsule-badge { position: absolute; left: 50%; z-index: 1; transform: translateX(-50%); border-radius: 999px; background: #fff; padding: 2px 9px; font-size: 12px; font-weight: 600; line-height: 18px; color: #25272B; box-shadow: 0 2px 6px rgba(37, 39, 43, 0.12); font-variant-numeric: tabular-nums; animation: fade-in 0.9s ease both; }
/* Short bars: badge floats just above the fill. Tall bars: badge sits inside the top. */
.capsule-badge-out { bottom: calc(var(--h) + 8px); }
.capsule-badge-in { bottom: calc(var(--h) - 30px); }

/* ---- Coverage tiles ---- */
.tile { border-radius: 12px; padding: 12px 16px; }
.tile-purple { background: linear-gradient(135deg, #FCE8EB, #FFFFFF); }
.tile-yellow { background: linear-gradient(135deg, #F6EBC3, #FBF6E6); }

/* ---- Bubbles ---- */
.bubble { display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 999px; box-shadow: 0 10px 22px -12px rgba(20, 25, 35, 0.5); transition: transform 0.2s; animation: pop-in 0.6s cubic-bezier(0.22, 1, 0.36, 1) both; }
.bubble:hover { transform: scale(1.06); }

/* ---- Line chart ---- */
.chart-dot { position: absolute; height: 12px; width: 12px; transform: translate(-50%, -50%); border-radius: 999px; border: 3px solid; background: #fff; box-shadow: 0 2px 6px rgba(37, 39, 43, 0.15); }
.tip { display: inline-flex; align-items: center; gap: 6px; border-radius: 999px; background: #25272B; padding: 5px 11px; font-size: 12px; font-weight: 600; color: #fff; font-variant-numeric: tabular-nums; }
.tip i { display: inline-block; height: 6px; width: 6px; border-radius: 999px; }

/* ---- Counsellor value pill ---- */
.value-pill { display: flex; min-width: 52px; flex-direction: column; align-items: center; border-radius: 14px; background: #FCE8EB; padding: 6px 10px; font-size: 16px; font-weight: 600; line-height: 18px; color: #A10E24; font-variant-numeric: tabular-nums; }
.value-pill small { font-size: 10px; font-weight: 500; color: #858891; }

/* ---- Animations ---- */
.view-swap { animation: fade-in 0.25s ease both; }
.bar-fill { width: var(--w); animation: grow-x 0.8s cubic-bezier(0.22, 1, 0.36, 1) both; }
.col-bar { height: var(--h); animation: grow-y 0.8s cubic-bezier(0.22, 1, 0.36, 1) both; }
.stack-seg { animation: fade-in 0.7s ease both; transition: filter 0.15s; }
.stack-seg:hover { filter: brightness(1.05); }
.donut-seg { transition: opacity 0.2s; animation: dash-in 0.9s cubic-bezier(0.22, 1, 0.36, 1) both; }
.plot-dot, .plot-range { animation: fade-in 0.8s ease both; }
@keyframes grow-x { from { width: 0; } to { width: var(--w); } }
@keyframes grow-y { from { height: 0; } to { height: var(--h); } }
@keyframes fade-in { from { opacity: 0; } to { opacity: 1; } }
@keyframes pop-in { from { opacity: 0; transform: scale(0.7); } to { opacity: 1; transform: scale(1); } }
@keyframes dash-in { from { stroke-dasharray: 0 100; } }

.toast-enter-active, .toast-leave-active { transition: opacity 0.2s ease, transform 0.2s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translate(-50%, 8px); }

@media (prefers-reduced-motion: reduce) {
	.view-swap, .bar-fill, .col-bar, .capsule-fill, .capsule-badge, .bubble, .stack-seg, .donut-seg, .plot-dot, .plot-range { animation: none; }
	.toast-enter-active, .toast-leave-active { transition: none; }
}

@media print {
	.no-print { display: none !important; }
	main { min-height: 0 !important; background: #fff !important; padding: 0 !important; }
	.print-show { display: block !important; break-inside: avoid-page; margin-top: 24px; }
	.viz-card { break-inside: avoid; box-shadow: none !important; border: 1px solid #e4e6ea; }
	.view-swap, .bar-fill, .col-bar, .capsule-fill, .capsule-badge, .bubble, .stack-seg, .donut-seg, .plot-dot, .plot-range { animation: none; }
}
</style>
