<template>
	<main class="min-h-[calc(100vh-68px)] bg-white px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
		<div class="mx-auto max-w-[1440px]">
			<!-- Header -->
			<div class="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
				<div>
					<p class="text-sm font-medium text-[#737780]">Programme oversight</p>
					<h1 class="mt-1 text-2xl font-semibold tracking-tight text-[#25272B] sm:text-[28px]">Session management</h1>
					<p class="mt-1 text-sm text-[#737780]">Review all counsellor schedules and activity, or select one counsellor to manage their appointments.</p>
				</div>
			</div>

			<!-- Counsellor selector -->
			<section class="mt-6 rounded-xl border border-[#E4E6EA] bg-white p-4 shadow-[0_1px_2px_rgba(20,25,35,0.03)] sm:p-5">
				<div class="grid gap-4 md:grid-cols-[minmax(0,420px)_minmax(0,1fr)] md:items-end">
					<div class="block">
						<span class="mb-1.5 block text-xs font-semibold text-[#555860]">Counsellor</span>
						<div class="relative" data-counsellor-menu>
							<button type="button" class="flex h-11 w-full items-center justify-between gap-3 rounded-lg border border-[#D9DBE0] bg-white px-3.5 text-left text-sm font-medium text-[#33353A] shadow-[0_1px_2px_rgba(20,25,35,0.03)] outline-none transition hover:border-[#BFC2C8] focus:border-[#C8102E] focus:ring-2 focus:ring-[#C8102E]/10" :aria-expanded="counsellorMenuOpen" aria-haspopup="listbox" @click="toggleCounsellorMenu">
								<span v-if="activeCounsellor" class="flex min-w-0 items-center gap-2.5">
									<span class="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-[#FCE8EB] text-[10px] font-bold text-[#B30F2A]">{{ initials(activeCounsellor.full_name) }}</span>
									<span class="truncate">{{ activeCounsellor.full_name }}</span>
								</span>
								<span v-else class="flex items-center gap-2.5 text-sm font-semibold text-[#33353A]"><span class="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-[#F4F5F7] text-[#62656D]"><UsersRound :size="13" /></span>All counsellors</span>
								<ChevronDown :size="16" class="shrink-0 text-[#737780] transition-transform" :class="counsellorMenuOpen ? 'rotate-180' : ''" />
							</button>
							<div v-if="counsellorMenuOpen" class="absolute left-0 right-0 z-30 mt-2 overflow-hidden rounded-xl border border-[#E4E6EA] bg-white shadow-[0_12px_30px_rgba(31,35,45,0.14)]" role="listbox" aria-label="Select counsellor">
								<div class="border-b border-[#ECEDEF] p-2">
									<span class="flex h-9 items-center gap-2 rounded-lg bg-[#F4F5F7] px-3">
										<Search :size="15" class="shrink-0 text-[#858891]" />
										<input ref="counsellorSearchRef" v-model="counsellorTerm" type="search" placeholder="Search counsellors" class="min-w-0 flex-1 border-0 bg-transparent text-sm text-[#33353A] outline-none placeholder:text-[#A0A2A8] focus:ring-0" />
									</span>
								</div>
								<div class="max-h-72 overflow-y-auto p-1.5">
									<button type="button" role="option" :aria-selected="selectedCounsellor === 'all'" class="flex w-full items-center justify-between gap-3 rounded-lg px-3 py-2.5 text-left text-sm transition" :class="selectedCounsellor === 'all' ? 'bg-[#FCE8EB] font-semibold text-[#A10E24]' : 'text-[#44474E] hover:bg-[#F7F7F8]'" @click="chooseCounsellor('all')"><span>All counsellors</span><Check v-if="selectedCounsellor === 'all'" :size="16" class="shrink-0 text-[#C8102E]" /></button>
									<button v-for="person in filteredCounsellors" :key="person.name" type="button" role="option" :aria-selected="selectedCounsellor === person.name" class="flex w-full items-center justify-between gap-3 rounded-lg px-3 py-2.5 text-left text-sm transition" :class="selectedCounsellor === person.name ? 'bg-[#FCE8EB] font-semibold text-[#A10E24]' : 'text-[#44474E] hover:bg-[#F7F7F8]'" @click="chooseCounsellor(person.name)">
										<span class="flex min-w-0 items-center gap-2.5">
											<span class="flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-[10px] font-bold" :class="selectedCounsellor === person.name ? 'bg-white text-[#B30F2A]' : 'bg-[#F4F5F7] text-[#62656D]'">{{ initials(person.full_name) }}</span>
											<span class="truncate">{{ person.full_name }}</span>
											<span v-if="!person.enabled" class="shrink-0 rounded-full bg-[#F4F5F7] px-2 py-0.5 text-[10px] font-semibold text-[#737780]">Inactive</span>
										</span>
										<Check v-if="selectedCounsellor === person.name" :size="16" class="shrink-0 text-[#C8102E]" />
									</button>
									<p v-if="!filteredCounsellors.length" class="px-3 py-6 text-center text-sm text-[#858891]">No counsellors found.</p>
								</div>
							</div>
						</div>
					</div>

					<div v-if="activeCounsellor" class="flex items-center gap-3 md:justify-end">
						<span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-[#FCE8EB] text-xs font-bold text-[#B30F2A]">{{ initials(activeCounsellor.full_name) }}</span>
						<div class="min-w-0">
							<p class="truncate text-sm font-semibold text-[#33353A]">{{ activeCounsellor.full_name }}</p>
							<p class="mt-0.5 text-xs text-[#555860]"><strong class="font-semibold text-[#33353A]">{{ activeCounsellor.active_caseload ?? 0 }}</strong> active clients in caseload</p>
							<p class="mt-0.5 text-[11px] text-[#858891]">{{ allSessions.length }} appointments loaded</p>
						</div>
						<span class="rounded-full px-2.5 py-1 text-xs font-semibold" :class="activeCounsellor.enabled ? 'bg-[#DCF3E4] text-[#146C3A]' : 'bg-[#E4E6EA] text-[#3A3F47]'">{{ activeCounsellor.enabled ? 'Active' : 'Inactive' }}</span>
					</div>
					<div v-else class="text-xs text-[#858891] md:text-right"><p class="font-semibold text-[#33353A]">All counsellors</p><p class="mt-0.5">{{ allSessions.length }} appointments loaded</p></div>
				</div>
				<ErrorMessage class="mt-3" :message="counsellors.error" />
			</section>

			<template v-if="hasSelection">
				<!-- Summary cards (also filter the calendar and the table) -->
				<section class="mt-5 grid grid-cols-2 gap-3 lg:grid-cols-5" aria-label="Appointment summary">
					<button v-for="card in cards" :key="card.key" type="button" class="group rounded-xl border bg-white p-4 text-left shadow-[0_1px_2px_rgba(20,25,35,0.03)] transition hover:-translate-y-0.5 hover:border-[#BFC2C8]" :class="selectedStatus === card.key ? 'border-[#C8102E] ring-2 ring-[#C8102E]/10' : 'border-[#E4E6EA]'" :aria-pressed="selectedStatus === card.key" @click="selectedStatus = card.key">
						<div class="flex items-center justify-between gap-2">
							<span class="text-xs font-semibold text-[#555860]">{{ card.label }}</span>
							<span class="flex h-8 w-8 items-center justify-center rounded-lg" :class="card.tone"><component :is="card.icon" :size="16" /></span>
						</div>
						<span class="mt-3 block text-[28px] font-semibold leading-none tabular-nums text-[#25272B]">{{ card.value }}</span>
					</button>
				</section>

				<!-- ============ Calendar ============ -->
				<section class="mt-5 overflow-hidden rounded-xl border border-[#E4E6EA] bg-white shadow-[0_1px_2px_rgba(20,25,35,0.03)]">
					<button type="button" class="flex w-full items-center gap-3 px-4 py-4 text-left transition hover:bg-[#FCFCFD] sm:px-5" :aria-expanded="calendarExpanded" @click="calendarExpanded = !calendarExpanded">
						<span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-[10px] bg-[#FCE8EB] text-[#A10E24]"><CalendarDays :size="19" /></span>
						<span class="min-w-0 flex-1"><span class="block text-sm font-semibold text-[#2B2F36]">Appointment calendar</span><span class="mt-0.5 block text-xs text-[#737780]">{{ calendarExpanded ? `${visibleCalendarEvents.length} appointments in view · Hide calendar` : 'Show weekly or monthly calendar' }}</span></span>
						<ChevronDown :size="17" class="shrink-0 text-[#737780] transition-transform" :class="calendarExpanded ? 'rotate-180' : ''" />
					</button>
					<div v-if="calendarExpanded">
					<!-- Toolbar -->
					<div class="flex flex-wrap items-center justify-between gap-3 border-b border-[#ECEDEF] px-4 py-3 sm:px-5">
						<div class="flex flex-wrap items-center gap-2">
							<div class="inline-flex rounded-lg bg-[#F4F5F7] p-0.5" role="group" aria-label="Calendar view">
								<button v-for="v in calViews" :key="v.key" type="button" class="cal-seg" :class="calView === v.key ? 'cal-seg-on' : ''" :aria-pressed="calView === v.key" @click="calView = v.key"><component :is="v.icon" :size="14" /> {{ v.label }}</button>
							</div>
							<div class="inline-flex items-center overflow-hidden rounded-lg border border-[#D9DBE0] bg-white shadow-[0_1px_2px_rgba(20,25,35,0.03)]">
								<button type="button" class="cal-nav" aria-label="Previous" @click="shiftPeriod(-1)"><ChevronLeft :size="16" /></button>
								<span class="min-w-[150px] select-none border-x border-[#ECEDEF] px-3 py-2 text-center text-sm font-semibold text-[#33353A]">{{ rangeLabel }}</span>
								<button type="button" class="cal-nav" aria-label="Next" @click="shiftPeriod(1)"><ChevronRight :size="16" /></button>
							</div>
							<button type="button" class="rounded-lg border border-[#D9DBE0] bg-white px-3 py-2 text-sm font-semibold text-[#44474E] shadow-[0_1px_2px_rgba(20,25,35,0.03)] transition hover:border-[#C8102E] hover:text-[#A10E24]" @click="goToToday">Today</button>
						</div>
						<div class="flex flex-wrap items-center gap-2">
							<span class="inline-flex items-center gap-1.5 rounded-lg border border-[#E4E6EA] bg-white px-2.5 py-2 text-xs font-medium text-[#62656D]"><Globe :size="14" class="text-[#858891]" /> {{ tzLabel }}</span>
							<label v-if="calView === 'week'" class="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-[#E4E6EA] bg-white px-2.5 py-2 text-xs font-medium text-[#62656D]"><input v-model="showWeekends" type="checkbox" class="accent-[#C8102E]" /> Weekends</label>
							<LoaderCircle v-if="calendar.loading" :size="16" class="animate-spin text-[#858891]" />
						</div>
					</div>

					<!-- Legend -->
					<div class="flex flex-wrap items-center justify-between gap-x-5 gap-y-2 border-b border-[#ECEDEF] bg-[#FAFAFB] px-4 py-2.5 sm:px-5">
						<ul class="flex flex-wrap items-center gap-x-4 gap-y-1.5">
							<li v-for="item in legend" :key="item.key" class="flex items-center gap-1.5 text-xs text-[#62656D]"><span class="h-2.5 w-2.5 rounded-sm" :style="{ background: item.border }"></span>{{ item.label }} <b class="font-semibold tabular-nums text-[#33353A]">{{ item.count }}</b></li>
						</ul>
						<p class="text-xs text-[#858891]">{{ visibleCalendarEvents.length }} appointment{{ visibleCalendarEvents.length === 1 ? '' : 's' }} in view · select one to {{ selectedCounsellor === 'all' ? 'manage or review it' : 'manage or review it' }}</p>
					</div>
					<ErrorMessage v-if="calendar.error" class="px-5 pt-4" :message="calendar.error" />

					<!-- Week view -->
					<div v-if="calView === 'week'" class="max-h-[720px] overflow-auto">
						<div :style="{ minWidth: `${64 + weekDates.length * 132}px` }">
							<div class="sticky top-0 z-20 grid border-b border-[#ECEDEF] bg-white" :style="gridCols">
								<div class="border-r border-[#ECEDEF]"></div>
								<div v-for="d in weekDates" :key="d.key" class="flex h-14 items-center justify-center gap-2 border-r border-[#ECEDEF] last:border-r-0" :class="d.today ? 'bg-[#FFF8F9]' : ''">
									<span class="text-xs font-semibold" :class="d.today ? 'text-[#A10E24]' : 'text-[#737780]'">{{ d.weekday }}</span>
									<span class="flex h-7 min-w-7 items-center justify-center rounded-full px-1 text-sm font-semibold tabular-nums" :class="d.today ? 'bg-[#C8102E] text-white' : 'text-[#33353A]'">{{ d.day }}</span>
								</div>
							</div>
							<div class="grid" :style="gridCols">
								<div class="cal-gutter relative border-r border-[#ECEDEF]" :style="{ height: `${gridHeight}px`, '--rh': `${rowH}px` }">
									<span v-for="h in hourLabels" :key="h.index" class="absolute inset-x-0 flex items-center justify-center text-[11px] font-medium text-[#858891]" :style="{ top: `${h.index * rowH}px`, height: `${rowH}px` }">{{ h.label }}</span>
								</div>
								<div v-for="d in weekDates" :key="d.key" class="cal-col relative border-r border-[#ECEDEF] last:border-r-0" :class="d.today ? 'cal-today' : ''" :style="{ height: `${gridHeight}px`, '--rh': `${rowH}px` }">
									<button
										v-for="item in layoutFor(d.key)" :key="item.event.name" type="button"
										class="cal-event"
										:class="item.clickable ? 'cursor-pointer' : 'cursor-default'"
										:style="eventStyle(item)"
										:title="`${item.range} · ${item.event.counsellor} · ${item.event.scholar_code} · ${item.event.session_type || 'Session'}`"
										@click="openCalendarEvent(item.event)"
									>
										<span class="flex items-start justify-between gap-1">
											<span class="truncate text-xs font-semibold text-[#25272B]">{{ item.event.scholar_code }}</span>
											<component :is="item.tone.icon" :size="13" class="mt-px shrink-0" :style="{ color: item.tone.border }" />
										</span>
										<span class="block truncate text-[11px] text-[#555860]">{{ item.range }}</span>
										<span v-if="item.height >= 66 && selectedCounsellor === 'all'" class="block truncate text-[11px] text-[#737780]">{{ item.event.counsellor }}</span>
										<span v-if="item.height >= 86 && item.lanes <= 2 && item.clickable" class="mt-1 inline-block text-[11px] font-semibold underline underline-offset-2" :style="{ color: item.tone.border }">{{ item.event.status === 'Scheduled' ? 'Manage' : 'Open case history' }}</span>
									</button>
									<div v-if="d.today && nowTop !== null" class="pointer-events-none absolute inset-x-0 z-10 flex items-center" :style="{ top: `${nowTop}px` }">
										<span class="-ml-1 h-2 w-2 rounded-full bg-[#C8102E]"></span><span class="h-px flex-1 bg-[#C8102E]"></span>
									</div>
								</div>
							</div>
						</div>
					</div>

					<!-- Month view -->
					<div v-else>
						<div class="grid grid-cols-7 border-b border-[#ECEDEF] bg-[#FAFAFB] text-center text-[11px] font-semibold uppercase tracking-wide text-[#858891]"><div v-for="day in weekDays" :key="day" class="py-2.5">{{ day }}</div></div>
						<div class="grid grid-cols-7">
							<div v-for="cell in calendarCells" :key="cell.key" class="min-h-28 border-b border-r border-[#ECEDEF] p-2 last:border-r-0 [&:nth-child(7n)]:border-r-0" :class="cell.inMonth ? 'bg-white' : 'cal-hatch'">
								<div class="mb-1 flex items-center justify-between">
									<button type="button" class="flex h-7 w-7 items-center justify-center rounded-full text-xs font-semibold transition" :class="cell.today ? 'bg-[#C8102E] text-white' : cell.inMonth ? 'text-[#44474E] hover:bg-[#F4F5F7]' : 'text-[#B8BBC1] hover:bg-[#F4F5F7]'" :title="`Open week of ${cell.key}`" @click="goToDay(cell.key)">{{ cell.day }}</button>
									<span v-if="cell.events.length" class="text-[10px] font-medium text-[#858891]">{{ cell.events.length }} session{{ cell.events.length === 1 ? '' : 's' }}</span>
								</div>
								<div class="space-y-1">
									<button v-for="event in cell.events.slice(0, 3)" :key="event.name" type="button" class="block w-full truncate rounded-md border-l-[3px] px-2 py-1 text-left text-[10px] leading-4" :style="{ background: toneFor(event).bg, borderColor: toneFor(event).border, color: toneFor(event).ink }" :title="`${clockTime(event.start) ? clockTime(event.start) + ' · ' : ''}${event.counsellor} · ${event.scholar_code} · ${event.session_type || 'Session'}`" @click="openCalendarEvent(event)"><span class="font-semibold">{{ clockTime(event.start) }}</span> {{ selectedCounsellor === 'all' ? event.counsellor + ' · ' : '' }}{{ event.scholar_code }}</button>
									<button v-if="cell.events.length > 3" type="button" class="w-full rounded-md px-2 py-0.5 text-left text-[10px] font-semibold text-[#A10E24] hover:bg-[#FCE8EB]" @click="goToDay(cell.key)">+{{ cell.events.length - 3 }} more</button>
								</div>
							</div>
						</div>
					</div>

					<div v-if="selectedStatus === 'overdue'" class="border-t border-[#ECEDEF] p-4">
						<h3 class="mb-3 text-sm font-semibold text-[#A10E24]">Overdue appointments</h3>
						<div v-if="overdueEvents.length" class="grid gap-2 md:grid-cols-2">
							<button v-for="event in overdueEvents" :key="event.name" type="button" class="flex items-center justify-between gap-3 rounded-lg border border-[#F0C8CE] bg-[#FFF6F7] p-3 text-left hover:bg-[#FFF1F3]" @click="openCalendarEvent(event)"><span class="min-w-0"><span class="block truncate text-sm font-semibold text-[#33353A]">{{ event.scholar_code }} · {{ event.counsellor }}</span><span class="mt-1 block text-xs text-[#737780]">Was scheduled {{ dateTime(event.start) }} · {{ event.session_type }}</span></span><SlidersHorizontal :size="15" class="shrink-0 text-[#A10E24]" /></button>
						</div>
						<p v-else class="text-sm text-[#737780]">No overdue scheduled appointments in this period.</p>
					</div>
					</div>
				</section>

				<ErrorMessage class="mt-4" :message="sessions.error || manageSession.error" />

				<!-- Appointments -->
				<section class="mt-5 overflow-hidden rounded-xl border border-[#E4E6EA] bg-white shadow-[0_1px_2px_rgba(20,25,35,0.03)]">
					<div class="flex flex-wrap items-center justify-between gap-3 border-b border-[#ECEDEF] px-5 py-4">
						<div>
							<h2 class="text-base font-semibold text-[#25272B]">{{ searching ? 'Search results' : statusTitle }}</h2>
							<p class="mt-0.5 text-xs text-[#858891]">Grouped by client and identified by their APT number.</p>
						</div>
						<div class="flex flex-wrap items-center gap-2">
							<LoaderCircle v-if="sessions.loading" :size="16" class="animate-spin text-[#858891]" />
							<span class="flex h-9 w-full items-center gap-2 rounded-lg border border-[#D9DBE0] bg-white px-3 transition focus-within:border-[#C8102E] focus-within:ring-2 focus-within:ring-[#C8102E]/10 sm:w-72">
								<Search :size="15" class="shrink-0 text-[#858891]" />
								<input v-model="term" type="search" placeholder="Appointment ID, client or code" aria-label="Search appointments" class="min-w-0 flex-1 border-0 bg-transparent text-sm text-[#33353A] outline-none placeholder:text-[#A0A2A8] focus:ring-0" />
								<button v-if="term" type="button" class="shrink-0 text-xs font-medium text-[#858891] hover:text-[#33353A]" @click="term = ''">Clear</button>
							</span>
							<button v-if="sessionGroups.length > 1" type="button" class="inline-flex h-9 items-center gap-1.5 rounded-lg border border-[#D9DBE0] bg-white px-3 text-xs font-semibold text-[#44474E] transition hover:bg-[#F7F7F8]" @click="allCollapsed ? expandAll() : collapseAll()">
								<ChevronsUpDown :size="14" /> {{ allCollapsed ? 'Expand all' : 'Collapse all' }}
							</button>
							<span class="rounded-full bg-[#F4F5F7] px-2.5 py-1 text-xs font-semibold text-[#62656D]">{{ filteredSessions.length }} {{ searching ? 'found' : 'records' }}</span>
						</div>
					</div>

					<div v-if="sessions.loading && !allSessions.length" class="px-5 py-10"><PageLoader /></div>
					<div v-else-if="!filteredSessions.length" class="px-5 py-14 text-center">
						<span class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-[#F4F5F7] text-[#858891]"><CalendarClock :size="22" /></span>
						<p class="mt-3 text-sm font-semibold text-[#33353A]">{{ searching ? 'No matching appointments' : 'No appointments found' }}</p>
						<p class="mx-auto mt-1 max-w-sm text-sm text-[#858891]">{{ searching ? 'Try another appointment ID, client name or participant code.' : 'No appointments match this status for the selected counsellor.' }}</p>
					</div>

					<div v-else class="overflow-x-auto">
						<table class="w-full min-w-[920px] text-left text-sm">
							<thead>
								<tr class="bg-[#FAFAFB] text-[11px] font-semibold uppercase tracking-wide text-[#858891]">
									<th class="px-5 py-3">Appointment</th>
									<th class="px-4 py-3">Appointment for</th>
									<th class="px-4 py-3">Submitted on</th>
									<th class="px-4 py-3">Session</th>
									<th class="px-4 py-3">Status</th>
									<th class="px-5 py-3 text-right">Action</th>
								</tr>
							</thead>
							<template v-for="group in sessionGroups" :key="group.client_id || group.client_name">
								<tbody class="divide-y divide-[#F0F1F3] border-t border-[#ECEDEF]">
									<tr class="bg-[#FAFAFB]">
										<th colspan="6" class="p-0 text-left font-normal">
											<div class="flex items-center gap-3 px-5 py-3">
												<button type="button" class="flex min-w-0 flex-1 items-center gap-3 text-left" :aria-expanded="!isCollapsed(group)" @click="toggleClient(group)">
													<ChevronRight :size="16" class="shrink-0 text-[#858891] transition-transform" :class="isCollapsed(group) ? '' : 'rotate-90'" />
													<span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[#FCE8EB] text-[11px] font-bold text-[#B30F2A]">{{ initials(group.client_name) }}</span>
													<span class="min-w-0">
														<span class="block truncate text-sm font-semibold text-[#33353A]">{{ group.client_name || 'Client' }}</span>
														<span class="mt-0.5 block truncate text-xs text-[#858891]">{{ group.scholar_code || group.client_id }}</span>
													</span>
													<span class="ml-1 shrink-0 rounded-full bg-white px-2.5 py-1 text-xs font-semibold text-[#62656D] ring-1 ring-[#E4E6EA]">{{ group.appointments.length }} appointment{{ group.appointments.length === 1 ? '' : 's' }}</span>
												</button>
												<router-link v-if="group.client_id" :to="{ name: 'ProgrammeClientDetail', params: { name: group.client_id } }" class="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-[#D9DBE0] bg-white px-3 py-1.5 text-xs font-semibold text-[#33353A] shadow-sm transition hover:bg-[#F7F7F8]">
													<ExternalLink :size="13" /> View record
												</router-link>
											</div>
										</th>
									</tr>
									<tr v-for="row in group.appointments" v-show="!isCollapsed(group)" :key="row.name" class="transition hover:bg-[#FCFCFD]">
										<td class="whitespace-nowrap py-3.5 pl-[68px] pr-4 text-sm font-semibold text-[#33353A]">{{ row.name }}</td>
										<td class="whitespace-nowrap px-4 py-3.5 text-sm text-[#555860]">{{ dateTime(row.date_time) }}</td>
										<td class="whitespace-nowrap px-4 py-3.5 text-sm text-[#555860]">{{ row.status === 'Completed' ? dateTime(row.modified) : '—' }}</td>
										<td class="px-4 py-3.5 text-sm text-[#555860]">
											{{ row.session_type || '—' }}
											<span v-if="row.mode_of_contact" class="mt-0.5 block text-xs text-[#858891]">{{ row.mode_of_contact }}</span>
										</td>
										<td class="px-4 py-3.5"><Badge :label="row.overdue && row.status === 'Scheduled' ? 'Overdue' : row.status" :theme="row.overdue && row.status === 'Scheduled' ? 'red' : statusTheme(row.status)" /></td>
										<td class="px-5 py-3.5 text-right">
											<button v-if="row.status === 'Scheduled'" type="button" class="inline-flex items-center gap-1.5 rounded-lg border border-[#D9DBE0] bg-white px-3.5 py-2 text-sm font-semibold text-[#33353A] shadow-sm transition hover:border-[#C8102E] hover:text-[#A10E24]" @click="openSession(row)">
												<SlidersHorizontal :size="15" /> Manage
											</button>
											<button v-else-if="row.status === 'Completed'" type="button" class="inline-flex items-center gap-1.5 rounded-lg border border-[#D9DBE0] bg-white px-3.5 py-2 text-sm font-semibold text-[#33353A] shadow-sm transition hover:border-[#C8102E] hover:text-[#A10E24]" @click="openClientSession(row)">
												<ExternalLink :size="15" /> Open case history
											</button>
											<span v-else class="text-xs text-[#A0A2A8]">—</span>
										</td>
									</tr>
								</tbody>
							</template>
						</table>
					</div>

					<div v-if="allSessions.length" class="flex flex-wrap items-center justify-between gap-2 border-t border-[#ECEDEF] bg-[#FCFCFD] px-5 py-3">
						<p class="text-xs text-[#737780]">Showing {{ filteredSessions.length }} of {{ allSessions.length }} appointments across {{ sessionGroups.length }} client{{ sessionGroups.length === 1 ? '' : 's' }}</p>
						<p class="text-xs text-[#858891]">Only scheduled appointments can be managed.</p>
					</div>
				</section>

				<!-- Activity -->
				<section class="mt-5 overflow-hidden rounded-xl border border-[#E4E6EA] bg-white shadow-[0_1px_2px_rgba(20,25,35,0.03)]">
					<div class="flex flex-wrap items-center justify-between gap-2 border-b border-[#ECEDEF] px-5 py-4">
						<div>
							<h2 class="text-base font-semibold text-[#25272B]">{{ selectedCounsellor === 'all' ? 'All counsellor activity' : 'Counsellor activity' }}</h2>
							<p class="mt-0.5 text-xs text-[#858891]">{{ selectedCounsellor === 'all' ? 'Combined appointment, client and account activity for counsellors in this programme.' : 'Appointment, client and account activity recorded for this counsellor.' }}</p>
						</div>
						<div class="flex items-center gap-2">
							<LoaderCircle v-if="activity.loading" :size="16" class="animate-spin text-[#858891]" />
							<span v-if="activityTotal" class="rounded-full bg-[#F4F5F7] px-2.5 py-1 text-xs font-semibold text-[#62656D]">{{ activityRows.length }} of {{ activityTotal }}</span>
						</div>
					</div>
					<ActivityTable :rows="activityRows" :loading="activity.loading" />
					<div v-if="activityTotal > activityRows.length" class="flex justify-center border-t border-[#ECEDEF] bg-[#FCFCFD] px-5 py-3">
						<button type="button" class="inline-flex items-center gap-2 rounded-lg border border-[#D9DBE0] bg-white px-4 py-2 text-sm font-semibold text-[#33353A] shadow-sm transition hover:bg-[#F7F7F8] disabled:cursor-wait disabled:opacity-60" :disabled="activity.loading" @click="loadMoreActivity">
							<LoaderCircle v-if="activity.loading" :size="15" class="animate-spin" /> Load more activity
						</button>
					</div>
					<ErrorMessage v-if="activity.error" class="px-5 pb-4" :message="activity.error" />
				</section>
			</template>

			<!-- Empty state -->
			<section v-else class="mt-5 rounded-xl border border-dashed border-[#D5D8DE] bg-white px-5 py-16 text-center">
				<span class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-[#F4F5F7] text-[#858891]"><UsersRound :size="22" /></span>
				<p class="mt-3 text-sm font-semibold text-[#33353A]">{{ sessions.loading ? 'Loading appointments' : 'Choose a counsellor' }}</p>
				<p class="mx-auto mt-1 max-w-sm text-sm text-[#858891]">{{ sessions.loading ? 'Loading all counsellor appointments.' : 'Select All counsellors or choose one counsellor to review appointments.' }}</p>
			</section>
		</div>

		<!-- Manage appointment modal -->
		<div v-if="selectedSession" class="fixed inset-0 z-50 flex items-center justify-center bg-[#1F232D]/40 p-4 backdrop-blur-[2px]" @click.self="closeSession">
			<form class="w-full max-w-lg overflow-hidden rounded-xl border border-[#E4E6EA] bg-white shadow-[0_24px_60px_rgba(31,35,45,0.25)]" role="dialog" aria-modal="true" aria-labelledby="manage-title" @submit.prevent="submitSessionAction">
				<div class="flex items-start justify-between gap-4 border-b border-[#ECEDEF] px-5 py-4">
					<div>
						<h2 id="manage-title" class="text-base font-semibold text-[#25272B]">Manage appointment</h2>
						<p class="mt-0.5 text-xs text-[#858891]">Reassign this session to another counsellor or cancel it.</p>
					</div>
					<button type="button" class="rounded-lg p-1.5 text-[#858891] transition hover:bg-[#F4F5F7] hover:text-[#33353A]" aria-label="Close" @click="closeSession"><X :size="18" /></button>
				</div>

				<div class="space-y-5 px-5 py-5">
					<div class="flex items-center gap-3 rounded-lg border border-[#ECEDEF] bg-[#FAFAFB] p-3.5">
						<span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-[#FCE8EB] text-xs font-bold text-[#B30F2A]">{{ initials(selectedSession.client_name) }}</span>
						<div class="min-w-0">
							<p class="truncate text-sm font-semibold text-[#33353A]">{{ selectedSession.client_name || selectedSession.scholar_code }}</p>
							<p class="mt-0.5 truncate text-xs text-[#858891]">{{ selectedSession.name }} · {{ dateTime(selectedSession.date_time) }}<span v-if="selectedSession.scholar_code"> · {{ selectedSession.scholar_code }}</span></p>
						</div>
					</div>

					<div>
						<span class="mb-1.5 block text-xs font-semibold text-[#555860]">Action</span>
						<div class="grid grid-cols-2 gap-2 rounded-xl bg-[#F4F5F7] p-1">
							<button type="button" class="flex h-10 items-center justify-center gap-2 rounded-lg text-sm font-semibold transition" :class="sessionAction === 'reassign' ? 'bg-white text-[#A10E24] shadow-sm ring-1 ring-[#E4E6EA]' : 'text-[#62656D] hover:text-[#33353A]'" @click="sessionAction = 'reassign'"><ArrowRightLeft :size="15" /> Reassign</button>
							<button type="button" class="flex h-10 items-center justify-center gap-2 rounded-lg text-sm font-semibold transition" :class="sessionAction === 'cancel' ? 'bg-white text-[#A10E24] shadow-sm ring-1 ring-[#E4E6EA]' : 'text-[#62656D] hover:text-[#33353A]'" @click="sessionAction = 'cancel'"><Ban :size="15" /> Cancel</button>
						</div>
					</div>

					<label v-if="sessionAction === 'reassign'" class="block">
						<span class="mb-1.5 block text-xs font-semibold text-[#555860]">New counsellor <span class="text-[#A10E24]">*</span></span>
						<select v-model="targetCounsellor" class="field" required>
							<option value="">Choose counsellor</option>
							<option v-for="person in counsellors.data || []" :key="person.name" :value="person.name" :disabled="!person.enabled || person.name === selectedSession.counsellor_id">{{ person.full_name }}{{ person.enabled ? '' : ' (inactive)' }}{{ person.name === selectedSession.counsellor_id ? ' (current)' : '' }}</option>
						</select>
					</label>
					<div v-else class="flex items-start gap-3 rounded-lg border border-[#F0C8CE] bg-[#FFF6F7] px-3.5 py-3 text-sm text-[#A10E24]" role="alert">
						<AlertTriangle :size="17" class="mt-0.5 shrink-0" />
						<p>Cancelling removes this appointment from the schedule. A reason is required for the audit trail.</p>
					</div>

					<label class="block">
						<span class="mb-1.5 block text-xs font-semibold text-[#555860]">Reason for this change <span class="text-[#A10E24]">*</span></span>
						<textarea v-model="actionReason" class="field" rows="3" required minlength="3" maxlength="2000" placeholder="Briefly explain why this change is needed" />
						<span class="mt-1 block text-right text-[11px] text-[#A0A2A8]">{{ actionReason.length }}/2000</span>
					</label>

					<ErrorMessage :message="manageSession.error" />
				</div>

				<div class="flex items-center justify-end gap-2 border-t border-[#ECEDEF] bg-[#FCFCFD] px-5 py-3.5">
					<button type="button" class="secondary" @click="closeSession">Close</button>
					<button type="submit" class="primary" :disabled="manageSession.loading">
						<LoaderCircle v-if="manageSession.loading" :size="15" class="mr-2 animate-spin" />
						{{ sessionAction === 'reassign' ? 'Reassign appointment' : 'Cancel appointment' }}
					</button>
				</div>
			</form>
		</div>
	</main>
</template>

<script setup>
import { createResource } from "frappe-ui"
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from "vue"
import { AlertTriangle, ArrowRightLeft, Ban, CalendarClock, CalendarDays, CalendarRange, Check, ChevronDown, ChevronLeft, ChevronRight, ChevronsUpDown, ClipboardCheck, ExternalLink, Globe, Layers, LoaderCircle, Search, SlidersHorizontal, UsersRound, X } from "lucide-vue-next"
import ActivityTable from "../components/ActivityTable.vue"
import { fmtDateTime } from "../data/format"
import { useRoute, useRouter } from "vue-router"

const route = useRoute()
const router = useRouter()
const selectedCounsellor = ref("all")
const selectedStatus = ref("all")
const selectedSession = ref(null)
const collapsedClients = ref(new Set())
const sessionAction = ref("reassign")
const targetCounsellor = ref("")
const actionReason = ref("")
const activityRows = ref([])
const activityTotal = ref(0)
const loadedCounsellor = ref("")
const term = ref("")
const counsellorTerm = ref("")
const counsellorMenuOpen = ref(false)
const counsellorSearchRef = ref(null)
let activityStart = 0
const weekDays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

const dateTime = (value) => value ? fmtDateTime(value) : "—"
const initials = (fullName) => (fullName || "Client").split(/\s+/).filter(Boolean).slice(0, 2).map((part) => part[0]).join("").toUpperCase()

const counsellors = createResource({ url: "krcti_mhpss.api.oversight.programme_counsellors" })
const sessions = createResource({ url: "krcti_mhpss.api.oversight.programme_sessions", onSuccess() { loadedCounsellor.value = selectedCounsellor.value } })
const calendar = createResource({ url: "krcti_mhpss.api.oversight.programme_calendar" })
const activity = createResource({
	url: "krcti_mhpss.api.oversight.programme_counsellor_activity",
	onSuccess(result) {
		const next = result.logs || []
		activityRows.value = activityStart ? [...activityRows.value, ...next] : next
		activityTotal.value = result.total || 0
		activityStart += next.length
	},
})
const manageSession = createResource({
	url: "krcti_mhpss.api.oversight.programme_manage_session",
	onSuccess() { selectedSession.value = null; loadAppointments(); loadCalendar() },
})

// ---------------- Calendar ----------------
const calViews = [
	{ key: "week", label: "Week", icon: CalendarDays },
	{ key: "month", label: "Month", icon: CalendarRange },
]
const calView = ref("week")
const calendarExpanded = ref(true)
const anchor = ref(startOfDay(new Date()))
const showWeekends = ref(true)
const rowH = 64
const nowTick = ref(Date.now())
let nowTimer = null

function startOfDay(date) { return new Date(date.getFullYear(), date.getMonth(), date.getDate()) }
const ymd = (date) => `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`
const parseKey = (key) => { const [y, m, d] = key.split("-").map(Number); return new Date(y, m - 1, d) }
const addDays = (date, n) => new Date(date.getFullYear(), date.getMonth(), date.getDate() + n)
const weekStartOf = (date) => addDays(startOfDay(date), -((date.getDay() + 6) % 7))
const parseDateTime = (value) => (value ? new Date(String(value).replace(" ", "T")) : null)
const eventDate = (event) => String(event.start || "").slice(0, 10)
const clockTime = (value) => { const d = parseDateTime(value); return d && !Number.isNaN(d.getTime()) ? d.toLocaleTimeString(undefined, { hour: "numeric", minute: "2-digit" }) : "" }
const shortTime = (minutes) => {
	const h = Math.floor(minutes / 60) % 24
	const m = minutes % 60
	const suffix = h >= 12 ? "PM" : "AM"
	const hh = h % 12 === 0 ? 12 : h % 12
	return m ? `${hh}:${String(m).padStart(2, "0")} ${suffix}` : `${hh} ${suffix}`
}
const tzLabel = (() => {
	const offset = -new Date().getTimezoneOffset() / 60
	const zone = (Intl.DateTimeFormat().resolvedOptions().timeZone || "Local").split("/").pop().replace(/_/g, " ")
	return `${zone} (UTC ${offset >= 0 ? "+" : "−"}${Math.abs(offset)})`
})()

// Status tones used by every calendar surface
const TONES = {
	scheduled: { label: "Scheduled", border: "#2457B7", bg: "#EEF3FF", ink: "#1B4DB1", icon: CalendarClock },
	overdue: { label: "Overdue", border: "#C8102E", bg: "#FFF1F3", ink: "#A10E24", icon: AlertTriangle },
	completed: { label: "Completed", border: "#16834A", bg: "#EBF7EF", ink: "#146C3A", icon: ClipboardCheck },
	cancelled: { label: "Cancelled", border: "#A0A2A8", bg: "#F4F5F7", ink: "#62656D", icon: Ban },
}
const toneKey = (event) => (event.status === "Scheduled" && event.overdue ? "overdue" : String(event.status || "scheduled").toLowerCase())
const toneFor = (event) => TONES[toneKey(event)] || TONES.scheduled

const allCalendarEvents = computed(() => (calendar.data || []).filter((event) => !selectedCounsellorFilter.value || event.counsellor_id === selectedCounsellorFilter.value))
const selectedCounsellorFilter = computed(() => (selectedCounsellor.value === "all" ? "" : selectedCounsellor.value))
const visibleCalendarEvents = computed(() => allCalendarEvents.value.filter((event) => {
	if (selectedStatus.value === "scheduled") return event.status === "Scheduled" && !event.overdue
	if (selectedStatus.value === "overdue") return event.status === "Scheduled" && event.overdue
	if (selectedStatus.value === "completed") return event.status === "Completed"
	if (selectedStatus.value === "cancelled") return event.status === "Cancelled"
	return true
}))
const overdueEvents = computed(() => allCalendarEvents.value.filter((event) => event.status === "Scheduled" && event.overdue).sort((a, b) => String(a.start).localeCompare(String(b.start))))
const legend = computed(() => Object.entries(TONES).map(([key, tone]) => ({ key, label: tone.label, border: tone.border, count: allCalendarEvents.value.filter((event) => toneKey(event) === key).length })))

// Period navigation
const weekStart = computed(() => weekStartOf(anchor.value))
const rangeLabel = computed(() => {
	if (calView.value === "month") return anchor.value.toLocaleDateString(undefined, { month: "long", year: "numeric" })
	const end = addDays(weekStart.value, 6)
	const sameYear = weekStart.value.getFullYear() === end.getFullYear()
	const start = weekStart.value.toLocaleDateString(undefined, { month: "short", day: "numeric", ...(sameYear ? {} : { year: "numeric" }) })
	return `${start} – ${end.toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" })}`
})
function shiftPeriod(direction) {
	const a = anchor.value
	anchor.value = calView.value === "month" ? new Date(a.getFullYear(), a.getMonth() + direction, 1) : addDays(a, direction * 7)
}
function goToToday() { anchor.value = startOfDay(new Date()) }
function goToDay(key) { anchor.value = parseKey(key); calView.value = "week" }

function loadCalendar() {
	let start
	let end
	if (calView.value === "month") {
		const first = new Date(anchor.value.getFullYear(), anchor.value.getMonth(), 1)
		const last = new Date(anchor.value.getFullYear(), anchor.value.getMonth() + 1, 0)
		start = weekStartOf(first)
		end = addDays(weekStartOf(last), 6)
	} else {
		start = weekStart.value
		end = addDays(start, 6)
	}
	calendar.submit({ date_from: ymd(start), date_to: ymd(end) })
}
watch([anchor, calView], loadCalendar)

// Week grid
const weekDates = computed(() => {
	const today = ymd(new Date())
	return Array.from({ length: 7 }, (_, i) => addDays(weekStart.value, i))
		.filter((date, i) => showWeekends.value || i < 5)
		.map((date) => ({ key: ymd(date), day: date.getDate(), weekday: date.toLocaleDateString(undefined, { weekday: "short" }), today: ymd(date) === today }))
})
const gridCols = computed(() => ({ gridTemplateColumns: `64px repeat(${weekDates.value.length}, minmax(0, 1fr))` }))

const minutesOf = (value) => { const d = parseDateTime(value); return d && !Number.isNaN(d.getTime()) ? d.getHours() * 60 + d.getMinutes() : null }
// Calendar records carry a start time only, so a one hour slot is used unless an end time is supplied
const spanOf = (event) => {
	const start = minutesOf(event.start)
	if (start === null) return null
	const supplied = minutesOf(event.end)
	const end = supplied !== null && supplied > start ? supplied : start + (Number(event.duration_minutes) > 0 ? Number(event.duration_minutes) : 60)
	return { start, end: Math.min(end, 24 * 60) }
}
const weekEvents = computed(() => {
	const keys = new Set(weekDates.value.map((d) => d.key))
	return visibleCalendarEvents.value.filter((event) => keys.has(eventDate(event)) && spanOf(event))
})
const hourRange = computed(() => {
	let first = 8
	let last = 18
	for (const event of weekEvents.value) {
		const span = spanOf(event)
		first = Math.min(first, Math.floor(span.start / 60))
		last = Math.max(last, Math.ceil(span.end / 60))
	}
	return { first: Math.max(0, first), last: Math.min(24, last) }
})
const gridHeight = computed(() => (hourRange.value.last - hourRange.value.first) * rowH)
const hourLabels = computed(() => Array.from({ length: hourRange.value.last - hourRange.value.first }, (_, index) => ({ index, label: shortTime((hourRange.value.first + index) * 60) })))

// Lay out overlapping appointments side by side
const weekLayout = computed(() => {
	const map = {}
	const first = hourRange.value.first
	for (const d of weekDates.value) {
		const items = weekEvents.value
			.filter((event) => eventDate(event) === d.key)
			.map((event) => ({ event, ...spanOf(event) }))
			.sort((a, b) => a.start - b.start || a.end - b.end)
		const placed = []
		let cluster = []
		let clusterEnd = -1
		const flush = () => {
			const lanes = Math.max(1, ...cluster.map((item) => item.lane + 1))
			cluster.forEach((item) => { item.lanes = lanes })
			placed.push(...cluster)
			cluster = []
		}
		let laneEnds = []
		for (const item of items) {
			if (cluster.length && item.start >= clusterEnd) { flush(); laneEnds = [] }
			let lane = laneEnds.findIndex((end) => end <= item.start)
			if (lane === -1) { lane = laneEnds.length; laneEnds.push(item.end) } else laneEnds[lane] = item.end
			item.lane = lane
			clusterEnd = Math.max(clusterEnd, item.end)
			cluster.push(item)
		}
		if (cluster.length) flush()
		map[d.key] = placed.map((item) => {
			const height = Math.max(34, ((item.end - item.start) / 60) * rowH - 4)
			return {
				event: item.event,
				lane: item.lane,
				lanes: item.lanes,
				top: ((item.start - first * 60) / 60) * rowH + 2,
				height,
				range: `${shortTime(item.start)} – ${shortTime(item.end)}`,
				tone: toneFor(item.event),
				clickable: item.event.status === "Scheduled" || item.event.status === "Completed",
			}
		})
	}
	return map
})
const layoutFor = (key) => weekLayout.value[key] || []
const eventStyle = (item) => ({
	top: `${item.top}px`,
	height: `${item.height}px`,
	left: `calc(${(item.lane / item.lanes) * 100}% + 3px)`,
	width: `calc(${100 / item.lanes}% - 6px)`,
	background: item.tone.bg,
	borderLeftColor: item.tone.border,
})
const nowTop = computed(() => {
	const now = new Date(nowTick.value)
	const minutes = now.getHours() * 60 + now.getMinutes()
	const top = ((minutes - hourRange.value.first * 60) / 60) * rowH
	return top >= 0 && top <= gridHeight.value ? top : null
})

// Month grid
const calendarCells = computed(() => {
	const year = anchor.value.getFullYear()
	const month = anchor.value.getMonth()
	const first = new Date(year, month, 1)
	const offset = (first.getDay() + 6) % 7
	const count = new Date(year, month + 1, 0).getDate()
	const total = Math.ceil((offset + count) / 7) * 7
	const today = ymd(new Date())
	return Array.from({ length: total }, (_, index) => {
		const date = new Date(year, month, index - offset + 1)
		const key = ymd(date)
		return { key, day: date.getDate(), inMonth: date.getMonth() === month, today: key === today, events: visibleCalendarEvents.value.filter((event) => eventDate(event) === key).sort((a, b) => String(a.start).localeCompare(String(b.start))) }
	})
})

function openCalendarEvent(event) {
	const row = { name: event.name, client_id: event.client_id, client_name: event.scholar_code, scholar_code: event.scholar_code, counsellor_id: event.counsellor_id, date_time: event.start, modified: event.modified, session_type: event.session_type, mode_of_contact: event.mode, status: event.status, overdue: event.overdue }
	if (row.status === "Scheduled") openSession(row)
	else if (row.status === "Completed") openClientSession(row)
}

// ---------------- Counsellor dropdown ----------------
const activeCounsellor = computed(() => (counsellors.data || []).find((person) => person.name === selectedCounsellor.value) || null)
const hasSelection = computed(() => loadedCounsellor.value === selectedCounsellor.value && Boolean(sessions.data))
const filteredCounsellors = computed(() => {
	const q = counsellorTerm.value.trim().toLowerCase()
	const list = counsellors.data || []
	return q ? list.filter((person) => (person.full_name || "").toLowerCase().includes(q)) : list
})
function toggleCounsellorMenu() {
	counsellorMenuOpen.value = !counsellorMenuOpen.value
	if (counsellorMenuOpen.value) {
		counsellorTerm.value = ""
		nextTick(() => counsellorSearchRef.value?.focus())
	}
}
function chooseCounsellor(name) {
	selectedCounsellor.value = name
	counsellorMenuOpen.value = false
}
function onOutsideClick(event) {
	if (!event.target.closest("[data-counsellor-menu]")) counsellorMenuOpen.value = false
}
function onKeydown(event) {
	if (event.key !== "Escape") return
	if (selectedSession.value) closeSession()
	else counsellorMenuOpen.value = false
}

// ---------------- Sessions ----------------
const allSessions = computed(() => loadedCounsellor.value === selectedCounsellor.value ? (sessions.data || []) : [])
const searching = computed(() => term.value.trim().length > 0)
const statusTitle = computed(() => ({ all: "All appointments", scheduled: "Scheduled appointments", overdue: "Overdue appointments", completed: "Completed appointments", cancelled: "Cancelled appointments" })[selectedStatus.value])

const filteredSessions = computed(() => {
	let rows = allSessions.value
	if (selectedStatus.value === "scheduled") rows = rows.filter((row) => row.status === "Scheduled" && !row.overdue)
	else if (selectedStatus.value === "overdue") rows = rows.filter((row) => row.status === "Scheduled" && row.overdue)
	else if (selectedStatus.value === "completed") rows = rows.filter((row) => row.status === "Completed")
	else if (selectedStatus.value === "cancelled") rows = rows.filter((row) => row.status === "Cancelled")
	const q = term.value.trim().toLowerCase()
	if (!q) return rows
	return rows.filter((row) => [row.name, row.client_name, row.client_id, row.scholar_code, row.session_type, row.mode_of_contact]
		.some((value) => (value || "").toLowerCase().includes(q)))
})
const sessionGroups = computed(() => {
	const groups = new Map()
	for (const row of filteredSessions.value) {
		const key = row.client_id || row.client_name || row.name
		if (!groups.has(key)) {
			groups.set(key, {
				client_id: row.client_id,
				client_name: row.client_name,
				scholar_code: row.scholar_code,
				appointments: [],
			})
		}
		groups.get(key).appointments.push(row)
	}
	return [...groups.values()].sort((a, b) => (a.scholar_code || a.client_name || "").localeCompare(b.scholar_code || b.client_name || ""))
})
const cards = computed(() => [
	{ key: "all", label: "All appointments", value: allSessions.value.length, icon: Layers, tone: "bg-[#F4F5F7] text-[#62656D]" },
	{ key: "scheduled", label: "Scheduled", value: allSessions.value.filter((row) => row.status === "Scheduled" && !row.overdue).length, icon: CalendarClock, tone: "bg-[#E0EAFD] text-[#1B4DB1]" },
	{ key: "overdue", label: "Overdue", value: allSessions.value.filter((row) => row.status === "Scheduled" && row.overdue).length, icon: AlertTriangle, tone: "bg-[#FBE0E4] text-[#A10E24]" },
	{ key: "completed", label: "Completed", value: allSessions.value.filter((row) => row.status === "Completed").length, icon: ClipboardCheck, tone: "bg-[#DCF3E4] text-[#146C3A]" },
	{ key: "cancelled", label: "Cancelled", value: allSessions.value.filter((row) => row.status === "Cancelled").length, icon: Ban, tone: "bg-[#E4E6EA] text-[#3A3F47]" },
])
const statusTheme = (status) => ({ Scheduled: "blue", Completed: "green", Cancelled: "gray" })[status] || "gray"

// ---------------- Group collapse ----------------
const groupKey = (group) => group.client_id || group.client_name
const isCollapsed = (group) => collapsedClients.value.has(groupKey(group))
const allCollapsed = computed(() => sessionGroups.value.length > 0 && sessionGroups.value.every((group) => isCollapsed(group)))
function toggleClient(group) {
	const next = new Set(collapsedClients.value)
	const key = groupKey(group)
	if (next.has(key)) next.delete(key)
	else next.add(key)
	collapsedClients.value = next
}
function collapseAll() { collapsedClients.value = new Set(sessionGroups.value.map(groupKey)) }
function expandAll() { collapsedClients.value = new Set() }

// ---------------- Loading ----------------
function loadAppointments() {
	if (selectedCounsellor.value === "all") sessions.submit({})
	else if (selectedCounsellor.value) sessions.submit({ counsellor: selectedCounsellor.value })
}
function loadActivity(start = 0) {
	if (!selectedCounsellor.value) return
	activityStart = start
	const filters = { start, page_length: 100 }
	if (selectedCounsellor.value !== "all") filters.user = selectedCounsellor.value
	activity.submit(filters)
}
function loadMoreActivity() { loadActivity(activityStart) }
watch(selectedCounsellor, (user) => {
	activityRows.value = []
	activityTotal.value = 0
	selectedStatus.value = "all"
	term.value = ""
	collapsedClients.value = new Set()
	if (user === "all") {
		sessions.submit({})
		loadActivity()
	} else if (user) {
		sessions.submit({ counsellor: user })
		loadActivity()
	}
})
onMounted(() => {
	counsellors.submit()
	loadCalendar()
	if (!route.query.counsellor) { sessions.submit({}); loadActivity() }
	document.addEventListener("click", onOutsideClick)
	document.addEventListener("keydown", onKeydown)
	nowTimer = setInterval(() => { nowTick.value = Date.now() }, 60000)
})
watch([() => route.query.counsellor, () => counsellors.data], ([requested, people]) => {
	if (!requested || !people) return
	const match = people.find((person) => person.name === requested)
	if (match) chooseCounsellor(match.name)
}, { immediate: true })
onUnmounted(() => {
	document.removeEventListener("click", onOutsideClick)
	document.removeEventListener("keydown", onKeydown)
	clearInterval(nowTimer)
})

// ---------------- Manage modal ----------------
function openSession(row) {
	selectedSession.value = row
	targetCounsellor.value = ""
	actionReason.value = ""
	sessionAction.value = "reassign"
}
function closeSession() { selectedSession.value = null }
function openClientSession(row) {
	if (!row.client_id) return
	router.push({ name: "ProgrammeClientDetail", params: { name: row.client_id }, query: { tab: "history", session: row.name } })
}
function submitSessionAction() {
	manageSession.submit({ name: selectedSession.value.name, action: sessionAction.value, counsellor: targetCounsellor.value, reason: actionReason.value })
}
</script>

<style scoped>
.field { display: block; width: 100%; min-height: 44px; border: 1px solid #d9dbe0; border-radius: 10px; background: #fff; padding: 10px 12px; font-family: inherit; font-size: 14px; line-height: 20px; color: #33353a; transition: border-color 0.15s, box-shadow 0.15s; }
.field::placeholder { color: #a0a2a8; }
.field:hover { border-color: #bfc2c8; }
.field:focus { outline: none; border-color: #c8102e; box-shadow: 0 0 0 3px rgba(200, 16, 46, 0.12); }
textarea.field { resize: vertical; }

.primary, .secondary { display: inline-flex; min-height: 42px; align-items: center; justify-content: center; border-radius: 10px; padding: 0 16px; font-size: 14px; font-weight: 600; transition: background 0.15s, border-color 0.15s; }
.primary { background: #c8102e; color: #fff; }
.primary:hover:not(:disabled) { background: #a10e24; }
.primary:disabled { opacity: 0.6; cursor: wait; }
.secondary { border: 1px solid #d9dbe0; background: #fff; color: #33353a; }
.secondary:hover { background: #f7f7f8; }

/* ---------- Calendar ---------- */
.cal-seg { display: inline-flex; align-items: center; gap: 6px; border-radius: 6px; padding: 6px 12px; font-size: 13px; font-weight: 600; color: #62656d; transition: background 0.15s, color 0.15s; }
.cal-seg:hover { color: #25272b; }
.cal-seg-on { background: #fff; color: #a10e24; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.12); }
.cal-nav { display: flex; height: 38px; width: 36px; align-items: center; justify-content: center; color: #62656d; transition: background 0.15s, color 0.15s; }
.cal-nav:hover { background: #f7f7f8; color: #a10e24; }

/* Hour lines plus a soft diagonal hatch on empty time, as in the reference */
.cal-gutter { background-color: #fff; background-image: linear-gradient(to bottom, #ecedef 1px, transparent 1px); background-size: 100% var(--rh); }
.cal-col {
	background-color: #fff;
	background-image:
		linear-gradient(to bottom, #ecedef 1px, transparent 1px),
		repeating-linear-gradient(135deg, rgba(20, 25, 35, 0.03) 0 1px, transparent 1px 7px);
	background-size: 100% var(--rh), auto;
}
.cal-today { background-color: #fffbfb; }
.cal-hatch { background-color: #fafafb; background-image: repeating-linear-gradient(135deg, rgba(20, 25, 35, 0.03) 0 1px, transparent 1px 7px); }

.cal-event { position: absolute; overflow: hidden; border-left-width: 3px; border-left-style: solid; border-radius: 8px; padding: 6px 8px; text-align: left; box-shadow: 0 1px 2px rgba(20, 25, 35, 0.05); transition: box-shadow 0.15s, transform 0.15s; }
.cal-event:hover { z-index: 5; box-shadow: 0 6px 16px -6px rgba(20, 25, 35, 0.25); transform: translateY(-1px); }
.cal-event:focus-visible { outline: 2px solid rgba(200, 16, 46, 0.45); outline-offset: 1px; }
</style>
