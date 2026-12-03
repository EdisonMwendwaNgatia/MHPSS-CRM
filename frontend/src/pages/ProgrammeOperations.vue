<template>
	<main class="min-h-[calc(100vh-68px)] bg-white px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
		<div class="mx-auto max-w-[1440px]">
			<!-- ============ Client detail ============ -->
			<template v-if="kind === 'client'">
				<PageLoader v-if="client.loading && !client.data" />
				<template v-else-if="client.data">
					<!-- Breadcrumb -->
					<div class="mb-5 text-sm text-[#737780]">
						<router-link :to="{ name: 'ProgrammeClients' }" class="hover:text-[#A10E24]">Programme clients</router-link>
						<span class="px-2">/</span><span class="font-semibold text-[#25272B]">{{ client.data.scholar_code || client.data.full_name }}</span>
					</div>

					<!-- Profile header -->
					<section class="rounded-xl border border-[#E4E6EA] bg-white p-5 shadow-[0_1px_2px_rgba(20,25,35,0.03)] sm:p-6">
						<div class="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
							<div class="flex min-w-0 items-center gap-4">
								<span class="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-[#FCE8EB] text-lg font-bold text-[#B30F2A] sm:h-16 sm:w-16 sm:text-xl">{{ initials(client.data.full_name) }}</span>
								<div class="min-w-0">
									<p class="text-xs font-semibold uppercase tracking-wide text-[#A10E24]">Programme client</p>
									<h1 class="mt-0.5 truncate text-2xl font-semibold tracking-tight text-[#25272B] sm:text-[28px]">{{ client.data.full_name }}</h1>
									<div class="mt-2 flex flex-wrap items-center gap-2">
										<span v-if="client.data.scholar_code" class="rounded-full bg-[#FCE8EB] px-2.5 py-1 text-xs font-semibold text-[#A10E24]">{{ client.data.scholar_code }}</span>
										<span v-if="client.data.programme_case_status" class="rounded-full bg-[#E0EAFD] px-2.5 py-1 text-xs font-semibold text-[#1B4DB1]">{{ client.data.programme_case_status }}</span>
										<span v-if="client.data.programme_stream" class="rounded-full bg-[#F4F5F7] px-2.5 py-1 text-xs font-semibold text-[#62656D]">{{ client.data.programme_stream }}</span>
									</div>
								</div>
							</div>
							<router-link :to="{ name: 'ProgrammeClients' }" class="inline-flex shrink-0 items-center justify-center gap-2 self-start rounded-lg border border-[#D9DBE0] bg-white px-4 py-2.5 text-sm font-semibold text-[#33353A] shadow-sm transition hover:bg-[#F7F7F8] sm:self-auto">
								<ArrowLeft :size="16" /> Programme clients
							</router-link>
						</div>
					</section>

					<!-- Summary cards -->
					<section class="mt-5 grid grid-cols-2 gap-3 lg:grid-cols-4" aria-label="Session summary">
						<div v-for="card in summaryCards" :key="card.label" class="rounded-xl border border-[#E4E6EA] bg-white p-4 shadow-[0_1px_2px_rgba(20,25,35,0.03)]">
							<div class="flex items-center justify-between gap-2">
								<span class="text-xs font-semibold text-[#555860]">{{ card.label }}</span>
								<span class="flex h-8 w-8 items-center justify-center rounded-full" :class="card.tone"><component :is="card.icon" :size="16" /></span>
							</div>
							<span class="mt-3 block text-[28px] font-semibold leading-none tabular-nums text-[#25272B]">{{ card.value }}</span>
						</div>
					</section>

					<div class="mt-5 flex items-start gap-5 max-[900px]:flex-col">
						<!-- Client information -->
						<aside class="w-[340px] shrink-0 max-[900px]:w-full min-[901px]:sticky min-[901px]:top-6" aria-label="Client information">
							<section class="overflow-hidden rounded-xl border border-[#E4E6EA] bg-white shadow-[0_1px_2px_rgba(20,25,35,0.03)]">
								<div class="border-b border-[#ECEDEF] px-5 py-4">
									<h2 class="text-base font-semibold text-[#25272B]">Client information</h2>
									<p class="mt-0.5 text-xs text-[#858891]">Registration and referral details.</p>
								</div>
								<dl class="divide-y divide-[#F0F1F3] text-sm">
									<div v-for="item in clientInfo" :key="item.label" class="flex items-start justify-between gap-4 px-5 py-3">
										<dt class="shrink-0 text-xs font-semibold uppercase tracking-wide text-[#858891]">{{ item.label }}</dt>
										<dd v-if="item.editable" class="min-w-0 text-right font-medium text-[#33353A]">
											<div v-if="editingYearOfStudy" class="flex flex-wrap justify-end gap-2">
												<input v-model="yearOfStudyDraft" type="number" min="1" max="99" class="w-20 rounded-md border border-[#D5D8DE] px-2 py-1 text-sm" aria-label="Year of study" @keydown.enter.prevent="saveYearOfStudy" @keydown.esc="editingYearOfStudy = false" />
												<button type="button" class="rounded-md bg-[#A10E24] px-2 py-1 text-xs font-semibold text-white disabled:opacity-50" :disabled="yearOfStudyUpdate.loading" @click="saveYearOfStudy">{{ yearOfStudyUpdate.loading ? 'Saving…' : 'Save' }}</button>
												<button type="button" class="rounded-md border border-[#D5D8DE] px-2 py-1 text-xs font-semibold" :disabled="yearOfStudyUpdate.loading" @click="editingYearOfStudy = false">Cancel</button>
												<p v-if="yearOfStudyError" class="basis-full text-xs font-normal text-[#A10E24]">{{ yearOfStudyError }}</p>
											</div>
											<div v-else class="flex items-center justify-end gap-2">
												<span>{{ item.value || '—' }}</span>
												<button type="button" class="rounded p-1 text-[#737780] hover:bg-[#F4F5F7] hover:text-[#A10E24]" aria-label="Edit year of study" title="Edit year of study" @click="beginYearOfStudyEdit"><Pencil :size="14" /></button>
												</div>
										</dd>
										<dd v-else class="min-w-0 break-words text-right font-medium text-[#33353A]">{{ item.value || '—' }}</dd>
									</div>
								</dl>
							</section>
						</aside>

						<!-- Main card: tabs -->
						<section class="min-w-0 flex-1 overflow-hidden rounded-xl border border-[#E4E6EA] bg-white shadow-[0_1px_2px_rgba(20,25,35,0.03)]">
							<div class="flex gap-1 overflow-x-auto border-b border-[#ECEDEF] px-3 pt-2" role="tablist" aria-label="Client record">
								<button v-for="tab in mainTabs" :key="tab.key" type="button" role="tab" :aria-selected="activeTab === tab.key" class="relative inline-flex shrink-0 items-center gap-2 px-3 py-3 text-sm font-semibold transition" :class="activeTab === tab.key ? 'text-[#A10E24]' : 'text-[#737780] hover:text-[#33353A]'" @click="activeTab = tab.key">
									<component :is="tab.icon" :size="16" />
									{{ tab.label }}
									<span class="rounded-full px-2 py-0.5 text-[11px]" :class="activeTab === tab.key ? 'bg-[#FCE8EB] text-[#A10E24]' : 'bg-[#F4F5F7] text-[#62656D]'">{{ tab.badge }}</span>
									<span v-if="activeTab === tab.key" class="absolute inset-x-2 bottom-0 h-0.5 rounded-full bg-[#C8102E]"></span>
								</button>
							</div>

							<!-- ===== Case history tab ===== -->
							<div v-if="activeTab === 'history'">
								<div class="flex flex-wrap items-center justify-between gap-3 px-5 pb-1 pt-4">
									<div>
										<h2 class="text-base font-semibold text-[#25272B]">Case history</h2>
										<p class="mt-0.5 text-xs text-[#858891]">Newest sessions first. Select a session to see its details.</p>
									</div>
									<button v-if="expandableIds.length" type="button" class="inline-flex items-center gap-1.5 rounded-lg border border-[#D9DBE0] bg-white px-3 py-1.5 text-xs font-semibold text-[#44474E] transition hover:bg-[#F7F7F8]" @click="toggleAll">
										<ChevronsUpDown :size="14" /> {{ allOpen ? 'Collapse all' : 'Expand all' }}
									</button>
								</div>

								<div v-if="history.length" class="flex flex-wrap gap-2 px-5 pb-4 pt-3" role="tablist" aria-label="Filter by status">
									<button v-for="tab in historyTabs" :key="tab.key" type="button" role="tab" :aria-selected="historyFilter === tab.key" class="inline-flex items-center gap-2 rounded-lg border px-3 py-1.5 text-xs font-semibold transition" :class="historyFilter === tab.key ? 'border-[#C8102E] bg-[#FFF8F9] text-[#A10E24] ring-2 ring-[#C8102E]/10' : 'border-[#D9DBE0] bg-white text-[#44474E] hover:bg-[#F7F7F8]'" @click="historyFilter = tab.key">
										{{ tab.label }}
										<span class="rounded-full px-1.5 py-0.5 text-[10px]" :class="historyFilter === tab.key ? 'bg-white text-[#A10E24]' : 'bg-[#F4F5F7] text-[#62656D]'">{{ tab.count }}</span>
									</button>
								</div>

								<ol v-if="filteredHistory.length" class="space-y-3 border-t border-[#ECEDEF] bg-[#FCFCFD] p-4 sm:p-5">
									<li v-for="entry in filteredHistory" :id="`case-entry-${entry.name}`" :key="entry.name" class="overflow-hidden rounded-xl border border-l-4 border-[#E4E6EA] bg-white" :class="entryBar(entry)">
										<button type="button" class="flex w-full items-center justify-between gap-4 px-4 py-3.5 text-left transition sm:px-5" :class="hasBody(entry) ? 'cursor-pointer hover:bg-[#FCFCFD]' : 'cursor-default'" :disabled="!hasBody(entry)" :aria-expanded="hasBody(entry) ? isOpen(entry) : undefined" :aria-controls="`entry-${entry.name}`" @click="toggleEntry(entry.name)">
											<span class="flex min-w-0 items-center gap-3">
												<span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full" :class="entryIconTone(entry)">
													<ClipboardCheck v-if="entry.status === 'Completed'" :size="17" /><Ban v-else-if="entry.status === 'Cancelled'" :size="17" /><CalendarClock v-else :size="17" />
												</span>
												<span class="min-w-0">
															<span class="block text-sm font-semibold text-[#25272B]">{{ fmtDate(entry.date_time) }}</span>
															<span class="mt-0.5 block text-xs font-semibold text-[#555860]">Session time: {{ fmtTime(entry.date_time) }}<template v-if="entry.status === 'Completed' && entry.duration_minutes"> · Duration: {{ entry.duration_minutes }} minutes</template></span>
															<span class="mt-0.5 block truncate text-xs text-[#737780]">{{ entry.session_type }}<template v-if="entry.mode_of_contact"> · {{ entry.mode_of_contact }}</template><template v-if="entry.counsellor_name"> · {{ entry.counsellor_name }}</template></span>
															<span v-if="entry.status === 'Completed' && entry.modified" class="mt-1 block text-xs font-medium text-[#146C3A]">Submitted: {{ dateTime(entry.modified) }}</span>
												</span>
											</span>
											<span class="flex shrink-0 items-center gap-3">
												<Badge :label="entry.overdue ? 'Overdue' : entry.status" :theme="entry.overdue ? 'red' : statusTheme(entry.status)" />
												<ChevronDown v-if="hasBody(entry)" :size="16" class="text-[#737780] transition-transform" :class="isOpen(entry) ? 'rotate-180' : ''" />
											</span>
										</button>

											<div v-if="hasBody(entry) && isOpen(entry)" :id="`entry-${entry.name}`" class="space-y-3 border-t border-[#ECEDEF] px-4 py-4 sm:px-5">
												<div v-if="entry.status === 'Completed'" class="grid gap-3 sm:grid-cols-2">
													<div class="sm:col-span-2"><h3 class="text-xs font-semibold uppercase tracking-wide text-[#737780]">Recorded session details</h3><p class="mt-0.5 text-xs text-[#858891]">All fields completed by the counsellor are listed below.</p></div>
													<div v-for="item in entryDetails(entry)" :key="item.label" class="rounded-lg border border-[#ECEDEF] bg-[#FAFAFB] p-4" :class="item.wide ? 'sm:col-span-2' : ''">
														<span class="block text-[11px] font-semibold uppercase tracking-wide text-[#858891]">{{ item.label }}</span>
														<span class="mt-1.5 block whitespace-pre-line break-words text-sm font-medium text-[#2B2F36]">{{ item.value }}</span>
												</div>
											</div>

											<div v-if="entry.status === 'Completed' && entry.audio_recording" class="rounded-lg border border-[#ECEDEF] bg-[#FAFAFB] p-4">
												<span class="mb-2 flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wide text-[#858891]"><Volume2 :size="14" /> Session audio</span>
								<audio controls preload="none" crossorigin="use-credentials" class="w-full max-w-md"><source :src="backendUrl(entry.audio_recording)" /></audio>
											</div>

											<p v-for="referral in entry.referral_history || []" :key="`ref-${referral.referred_on}`" class="rounded-lg bg-[#E0EAFD] px-3.5 py-2.5 text-xs leading-5 text-[#1B4DB1]">
												<span class="font-semibold">Referred</span> {{ referral.from_name }} → {{ referral.to_name }} on {{ dateTime(referral.referred_on) }}. {{ referral.reason }}
											</p>
											<p v-for="action in entry.management_history || []" :key="`manage-${action.event_time}`" class="rounded-lg bg-[#F4F5F7] px-3.5 py-2.5 text-xs leading-5 text-[#555860]">
												<span class="font-semibold">{{ action.event_type }}</span> by {{ action.manager_name }} on {{ dateTime(action.event_time) }}: {{ action.reason }}<span v-if="action.to_name"> · {{ action.from_name }} → {{ action.to_name }}</span>
											</p>
										</div>
									</li>
								</ol>

								<div v-else class="border-t border-[#ECEDEF] px-5 py-14 text-center">
									<span class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-[#F4F5F7] text-[#858891]"><BookOpen :size="22" /></span>
									<p class="mt-3 text-sm font-semibold text-[#33353A]">{{ history.length ? 'No entries for this status' : 'No session history yet' }}</p>
									<p class="mx-auto mt-1 max-w-sm text-sm text-[#858891]">{{ history.length ? 'Choose another status above to see more entries.' : 'Sessions will appear here once they are booked or recorded.' }}</p>
								</div>
							</div>

							<!-- ===== Baseline survey tab ===== -->
							<div v-else>
								<div class="flex flex-wrap items-center justify-between gap-3 px-5 py-4">
									<div>
										<h2 class="text-base font-semibold text-[#25272B]">Baseline survey</h2>
										<p class="mt-0.5 text-xs text-[#858891]">{{ baselineSurvey ? `Cycle ${baselineSurvey.cycle || 1} · ${baselineStatusLabel}` : 'Not yet started' }}</p>
									</div>
									<span v-if="baselineSurvey" class="rounded-full px-2.5 py-1 text-xs font-semibold" :class="baselineStatusTone">{{ baselineSurvey.review_status || baselineSurvey.status || 'Pending' }}</span>
								</div>
								<div class="border-t border-[#ECEDEF] bg-[#FCFCFD] px-5 py-4">
									<div v-if="baselineCanStart || baselineWaitingClient" class="mb-4 max-w-md">
										<label for="baseline-consent" class="mb-1 block text-sm font-semibold text-[#33353A]">Client consent</label>
										<p class="mb-2 text-xs text-[#737780]">Record the client’s decision before sending the form or filling it on their behalf.</p>
									<select id="baseline-consent" v-model="baselineConsentValue" class="field w-full" aria-label="Client consent decision">
											<option value="">Select consent decision</option>
											<option value="Consented">Client consented</option>
											<option value="Declined">Client declined</option>
										</select>
									</div>
									<div class="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
										<div class="min-w-0">
											<p class="text-sm font-semibold text-[#33353A]">Client email</p>
											<p v-if="!editingEmail" class="mt-0.5 text-sm text-[#737780]">{{ client.data.email || 'No email provided' }}</p>
											<p v-if="!client.data.email && !editingEmail" class="mt-1 text-xs text-[#8A5200]">Email is required for the email path. You can still fill the form on the client’s behalf.</p>
										</div>
										<button v-if="!editingEmail && baselineSurvey?.review_status !== 'Verified'" type="button" class="inline-flex h-9 items-center justify-center gap-2 self-start rounded-lg border border-[#D9DBE0] bg-white px-3 text-xs font-semibold text-[#33353A] hover:bg-[#F7F7F8] sm:self-auto" @click="beginEmailEdit"><Pencil :size="14" /> {{ client.data.email ? 'Edit email' : 'Add email' }}</button>
									</div>
									<form v-if="editingEmail" class="mt-3 flex flex-col gap-2 sm:flex-row" @submit.prevent="saveClientEmail">
										<input v-model="emailDraft" class="field min-w-0 flex-1" type="email" maxlength="140" placeholder="name@example.com" aria-label="Client email address" />
										<button type="submit" class="primary" :disabled="emailUpdate.loading">Save email</button>
										<button type="button" class="secondary" @click="editingEmail = false">Cancel</button>
									</form>
									<ErrorMessage class="mt-2" :message="emailUpdate.error" />
									<div class="mt-4 flex flex-wrap gap-2" v-if="baselineCanStart || baselineWaitingClient">
		<button type="button" class="primary" :disabled="baselineStart.loading || !client.data.email || !(baselineConsentValue || baselineSurvey?.consent)" :title="!client.data.email ? 'Add a client email to send the baseline form, or fill it on their behalf.' : !(baselineConsentValue || baselineSurvey?.consent) ? 'Record the client’s consent decision first.' : ''" @click="startBaseline('email')"><Mail :size="15" /> {{ baselineWaitingClient ? 'Resend baseline form' : 'Send baseline form' }}</button>
		<button type="button" class="secondary" :disabled="baselineStart.loading || !(baselineConsentValue || baselineSurvey?.consent)" @click="startBaseline('staff')"><FileText :size="15" /> Fill on behalf of client</button>
		<button v-if="(baselineConsentValue || baselineSurvey?.consent) === 'Declined'" type="button" class="secondary" :disabled="baselineStart.loading" @click="startBaseline('declined')"><Ban :size="15" /> Record declined consent</button>
									</div>
									<p v-if="baselineWaitingClient" class="mt-2 text-xs text-[#737780]">Awaiting client submission for cycle {{ baselineSurvey.cycle }}. Resending keeps the same cycle and invalidates the previous link.</p>
									<div v-if="baselineAwaitingReview" class="mt-4 flex flex-wrap gap-2">
										<button type="button" class="primary" @click="reviewAction = 'verify'"><Check :size="15" /> Mark baseline verified</button>
										<button type="button" class="secondary" @click="reviewAction = 'reject'; rejectionReason = ''"><X :size="15" /> Reject submission</button>
									</div>
									<p v-if="baselineAwaitingReview" class="mt-2 text-xs text-[#737780]">Submitted {{ dateTime(baselineSurvey.completed_on) }} via {{ baselineSurvey.submitted_via || 'baseline form' }}. Review the answers below before deciding.</p>
									<div v-if="baselineVerified && !client.data.assigned_counsellor" class="mt-4 rounded-lg border border-[#B8E0C6] bg-[#F0FAF3] p-4">
										<p class="text-sm font-semibold text-[#176B37]">Baseline verified and locked</p>
										<p class="mt-1 text-xs text-[#4F6B58]">Assign a counsellor to complete the registration workflow.</p>
										<div class="mt-3 flex flex-col gap-2 sm:flex-row">
											<select v-model="selectedCounsellor" class="field min-w-0 flex-1" aria-label="Select counsellor to assign"><option value="">Select an active counsellor</option><option v-for="person in activeCounsellors" :key="person.name" :value="person.name">{{ person.full_name || person.name }}</option></select>
											<button type="button" class="primary" :disabled="!selectedCounsellor || assignment.loading" @click="assignCounsellor">Assign counsellor</button>
										</div>
									</div>
									<p v-if="baselineVerified && client.data.assigned_counsellor" class="mt-4 rounded-lg border border-[#B8E0C6] bg-[#F0FAF3] px-4 py-3 text-sm font-medium text-[#176B37]">Baseline verified and locked · assigned counsellor: {{ client.data.assigned_counsellor_name || client.data.assigned_counsellor }}</p>
									<ErrorMessage class="mt-3" :message="baselineStart.error || baselineReview.error || assignment.error" />
									<p v-if="baselineActionMessage" class="mt-3 rounded-lg border border-[#B8E0C6] bg-[#F0FAF3] px-3 py-2 text-xs font-medium text-[#176B37]" role="status">{{ baselineActionMessage }}</p>
									<div v-if="baselineCycles.length > 1" class="mt-4 border-t border-[#ECEDEF] pt-3">
										<p class="text-xs font-semibold text-[#555860]">Form cycle history</p>
										<ul class="mt-2 flex flex-wrap gap-2">
											<li v-for="cycle in baselineCycles" :key="cycle.name" class="rounded-full bg-white px-3 py-1.5 text-xs text-[#555860] ring-1 ring-[#E4E6EA]">Cycle {{ cycle.cycle }} · {{ cycle.review_status || cycle.status }}<template v-if="cycle.review_status === 'Rejected'"> · {{ cycle.review_notes }}</template></li>
										</ul>
									</div>
								</div>

								<div v-if="!baselineSurvey" class="border-t border-[#ECEDEF] px-5 py-14 text-center">
									<span class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-[#F4F5F7] text-[#858891]"><FileText :size="22" /></span>
									<p class="mt-3 text-sm font-semibold text-[#33353A]">No baseline survey recorded</p>
									<p class="mx-auto mt-1 max-w-sm text-sm text-[#858891]">Choose an email link or fill the same baseline form on the client’s behalf.</p>
								</div>

								<div v-else-if="baselineSurvey.status === 'Pending'" class="border-t border-[#ECEDEF] p-5">
									<div class="rounded-lg border border-[#D6E2F7] bg-[#F4F8FF] p-4 text-sm text-[#315184]">This cycle has not been submitted yet. Submitted answers will appear here for review.</div>
								</div>
								<div v-else-if="baselineSurvey.consent === 'Declined'" class="border-t border-[#ECEDEF] p-5">
									<div class="flex items-start gap-3 rounded-lg border border-[#ECEDEF] bg-[#FAFAFB] p-4">
										<span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#E4E6EA] text-[#3A3F47]"><Ban :size="17" /></span>
										<div>
											<p class="text-sm font-semibold text-[#33353A]">Consent declined</p>
											<p class="mt-1 text-sm text-[#737780]">{{ baselineSurvey.declined_reason || 'Not filled' }}</p>
										</div>
									</div>
								</div>

								<div v-else class="space-y-5 border-t border-[#ECEDEF] bg-[#FCFCFD] p-4 sm:p-5">
								<!-- Wellbeing rating and main concerns stay first; answer groups follow below. -->
									<div v-if="wellbeingScore !== null" class="rounded-xl border border-[#E4E6EA] bg-white p-4 sm:p-5">
										<div class="flex items-end justify-between gap-3">
											<div>
											<p class="text-[11px] font-semibold uppercase tracking-wide text-[#858891]">Wellbeing rating</p>
											<p class="mt-1 text-[28px] font-semibold leading-none text-[#25272B]">{{ wellbeingScore }}</p>
											</div>
											<p v-if="baselineSurvey.stress_frequency" class="text-right text-xs text-[#737780]">Recent stress<span class="mt-0.5 block text-sm font-semibold text-[#33353A]">{{ baselineSurvey.stress_frequency }}</span></p>
										</div>
										<div v-if="wellbeingProgress !== null" class="mt-4 h-2 overflow-hidden rounded-full bg-[#E4E6EA]">
											<div class="h-full rounded-full bg-[#C8102E] transition-all" :style="{ width: `${wellbeingProgress}%` }"></div>
										</div>
									</div>

									<!-- Main concerns chips -->
									<div v-if="concernList.length || baselineSurvey.main_concerns_other" class="rounded-xl border border-[#E4E6EA] bg-white p-4 sm:p-5">
										<p class="text-[11px] font-semibold uppercase tracking-wide text-[#858891]">Main concerns</p>
										<div class="mt-3 flex flex-wrap gap-2">
											<span v-for="item in concernList" :key="item" class="rounded-full bg-[#FCE8EB] px-3 py-1 text-xs font-semibold text-[#A10E24]">{{ item }}</span>
											<span v-if="baselineSurvey.main_concerns_other" class="rounded-full bg-[#F4F5F7] px-3 py-1 text-xs font-semibold text-[#555860]">Other: {{ baselineSurvey.main_concerns_other }}</span>
										</div>
									</div>

									<!-- Grouped answers -->
									<section v-for="group in surveyGroups" :key="group.title" class="overflow-hidden rounded-xl border border-[#E4E6EA] bg-white">
										<div class="flex items-center gap-2.5 border-b border-[#ECEDEF] px-4 py-3 sm:px-5">
											<span class="flex h-7 w-7 items-center justify-center rounded-full bg-[#F4F5F7] text-[#62656D]"><component :is="group.icon" :size="14" /></span>
											<h3 class="text-sm font-semibold text-[#25272B]">{{ group.title }}</h3>
										</div>
										<dl class="grid gap-3 p-4 sm:grid-cols-2 sm:p-5">
											<div v-for="[label, value, wide] in group.rows" :key="label" class="rounded-lg border border-[#ECEDEF] bg-[#FAFAFB] p-4" :class="wide ? 'sm:col-span-2' : ''">
												<dt class="text-[11px] font-semibold uppercase tracking-wide text-[#858891]">{{ label }}</dt>
												<dd class="mt-1.5 whitespace-pre-line break-words text-sm font-medium text-[#2B2F36]">{{ value }}</dd>
											</div>
										</dl>
									</section>
								</div>
							</div>
							<div v-if="baselineCycles.length > 1" class="border-t border-[#ECEDEF] px-5 py-4">
								<h3 class="text-sm font-semibold text-[#33353A]">Archived baseline submissions</h3>
								<details v-for="cycle in baselineCycles.slice(1)" :key="`archive-${cycle.name}`" class="mt-2 rounded-lg border border-[#E4E6EA] bg-white">
									<summary class="cursor-pointer px-4 py-3 text-sm font-medium text-[#555860]">Cycle {{ cycle.cycle }} · {{ cycle.review_status || cycle.status }} · {{ dateTime(cycle.completed_on) }}</summary>
									<dl class="grid gap-2 border-t border-[#ECEDEF] p-4 sm:grid-cols-2">
										<div v-for="[label, value] in archivedBaselineRows(cycle)" :key="label" class="rounded-md bg-[#FAFAFB] p-3">
											<dt class="text-[11px] font-semibold uppercase tracking-wide text-[#858891]">{{ label }}</dt><dd class="mt-1 whitespace-pre-line text-sm text-[#33353A]">{{ value || '—' }}</dd>
										</div>
									</dl>
									<p v-if="cycle.review_notes" class="border-t border-[#ECEDEF] px-4 py-3 text-xs text-[#A10E24]">Rejection note: {{ cycle.review_notes }}</p>
								</details>
							</div>
							<div v-if="reviewAction" class="fixed inset-0 z-50 flex items-center justify-center bg-[#17191D]/45 p-4" @click.self="reviewAction = ''">
								<section class="w-full max-w-md rounded-xl bg-white p-5 shadow-xl" role="alertdialog" aria-modal="true">
									<h2 class="text-lg font-semibold text-[#25272B]">{{ reviewAction === 'verify' ? 'Verify and lock baseline?' : 'Reject baseline submission?' }}</h2>
									<p v-if="reviewAction === 'verify'" class="mt-2 text-sm leading-6 text-[#555860]">Verifying locks this baseline permanently. It cannot be undone. Continue?</p>
									<label v-else class="mt-3 block text-sm font-medium text-[#555860]">Reason for rejection<textarea v-model="rejectionReason" class="field mt-1.5 min-h-24" maxlength="2000" required placeholder="Explain what needs correction"></textarea></label>
									<div class="mt-5 flex justify-end gap-2">
										<button type="button" class="secondary" @click="reviewAction = ''">Go back</button>
										<button type="button" class="primary" :disabled="baselineReview.loading || (reviewAction === 'reject' && rejectionReason.trim().length < 3)" @click="submitBaselineReview">{{ baselineReview.loading ? 'Saving…' : reviewAction === 'verify' ? 'Confirm verification' : 'Confirm rejection' }}</button>
									</div>
								</section>
							</div>
						</section>
					</div>
				</template>
				<ErrorMessage v-else :message="client.error" />
			</template>

			<!-- ============ Counsellor management ============ -->
			<template v-else-if="kind === 'counsellors'">
				<div class="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
					<div>
						<p class="text-sm font-medium text-[#737780]">Programme</p>
						<h1 class="mt-1 text-2xl font-semibold tracking-tight text-[#25272B] sm:text-[28px]">Counsellor management</h1>
						<p class="mt-1 text-sm text-[#737780]">Create and manage counsellor accounts for your programme.</p>
					</div>
					<button type="button" class="inline-flex items-center justify-center gap-2 self-start rounded-lg px-4 py-2.5 text-sm font-semibold shadow-sm transition sm:self-auto" :class="showCreate ? 'border border-[#D9DBE0] bg-white text-[#33353A] hover:bg-[#F7F7F8]' : 'bg-[#C8102E] text-white hover:bg-[#A10E24]'" :aria-expanded="showCreate" @click="showCreate = !showCreate">
						<X v-if="showCreate" :size="17" /><UserRoundPlus v-else :size="17" /> {{ showCreate ? 'Close' : 'Create counsellor' }}
					</button>
				</div>

				<!-- Create form -->
				<section v-if="showCreate" class="mt-6 overflow-hidden rounded-xl border border-[#E4E6EA] bg-white shadow-[0_1px_2px_rgba(20,25,35,0.03)]">
					<div class="border-b border-[#ECEDEF] px-5 py-4">
						<h2 class="text-base font-semibold text-[#25272B]">New counsellor account</h2>
						<p class="mt-0.5 text-xs text-[#858891]">The counsellor signs in with this email and password.</p>
					</div>
					<form class="grid gap-4 p-5 sm:grid-cols-2 sm:p-6" @submit.prevent="createCounsellor">
						<div>
							<label for="new-first-name" class="mb-1.5 block text-xs font-semibold text-[#555860]">First name <span class="text-[#A10E24]">*</span></label>
							<input id="new-first-name" v-model="newUser.first_name" class="field" required placeholder="First name" />
						</div>
						<div>
							<label for="new-last-name" class="mb-1.5 block text-xs font-semibold text-[#555860]">Last name</label>
							<input id="new-last-name" v-model="newUser.last_name" class="field" placeholder="Last name" />
						</div>
						<div>
							<label for="new-email" class="mb-1.5 block text-xs font-semibold text-[#555860]">Email <span class="text-[#A10E24]">*</span></label>
							<input id="new-email" v-model="newUser.email" class="field" required type="email" placeholder="name@example.com" />
						</div>
						<div>
							<label for="new-password" class="mb-1.5 block text-xs font-semibold text-[#555860]">Password <span class="text-[#A10E24]">*</span></label>
							<div class="relative">
								<input id="new-password" v-model="newUser.password" class="field pr-11" required :type="showPassword ? 'text' : 'password'" minlength="8" placeholder="At least 8 characters" />
								<button type="button" class="absolute right-2 top-1/2 -translate-y-1/2 rounded-md p-1.5 text-[#858891] transition hover:bg-[#F4F5F7] hover:text-[#33353A]" :aria-label="showPassword ? 'Hide password' : 'Show password'" @click="showPassword = !showPassword">
									<EyeOff v-if="showPassword" :size="16" /><Eye v-else :size="16" />
								</button>
							</div>
							<p class="mt-1.5 text-xs text-[#858891]">Use an uppercase letter, a number and a symbol.</p>
						</div>
						<ErrorMessage class="sm:col-span-2" :message="saveUser.error" />
						<div class="flex flex-col-reverse gap-2 border-t border-[#ECEDEF] pt-4 sm:col-span-2 sm:flex-row sm:justify-end">
							<button type="button" class="secondary" @click="showCreate = false">Cancel</button>
							<button class="primary" :disabled="saveUser.loading">
								<LoaderCircle v-if="saveUser.loading" :size="15" class="mr-2 animate-spin" />{{ saveUser.loading ? 'Creating…' : 'Create account' }}
							</button>
						</div>
					</form>
				</section>

				<!-- Search & filter -->
				<section class="mt-6 rounded-xl border border-[#E4E6EA] bg-white p-4 shadow-[0_1px_2px_rgba(20,25,35,0.03)] sm:p-5">
					<div class="grid gap-4 md:grid-cols-[minmax(0,1fr)_230px] md:items-end">
						<label class="block">
							<span class="mb-1.5 block text-xs font-semibold text-[#555860]">Search counsellors</span>
							<span class="flex h-11 items-center gap-2.5 rounded-lg border border-[#D9DBE0] bg-white px-3.5 transition focus-within:border-[#C8102E] focus-within:ring-2 focus-within:ring-[#C8102E]/10">
								<Search :size="17" class="shrink-0 text-[#858891]" />
								<input v-model="term" type="search" placeholder="Name or email" class="min-w-0 flex-1 border-0 bg-transparent text-sm text-[#33353A] outline-none placeholder:text-[#A0A2A8] focus:ring-0" />
								<button v-if="term" type="button" class="shrink-0 text-xs font-medium text-[#858891] hover:text-[#33353A]" @click="term = ''">Clear</button>
							</span>
						</label>
						<div class="block">
							<span class="mb-1.5 block text-xs font-semibold text-[#555860]">Account status</span>
							<div class="relative">
								<button type="button" class="flex h-11 w-full items-center justify-between rounded-lg border border-[#D9DBE0] bg-white px-3.5 text-left text-sm font-medium text-[#33353A] shadow-[0_1px_2px_rgba(20,25,35,0.03)] outline-none transition hover:border-[#BFC2C8] focus:border-[#C8102E] focus:ring-2 focus:ring-[#C8102E]/10" :aria-expanded="statusMenuOpen" aria-haspopup="listbox" @click="statusMenuOpen = !statusMenuOpen" @keydown.esc="statusMenuOpen = false">
									<span>{{ selectedStatus.label }}</span>
									<ChevronDown :size="16" class="shrink-0 text-[#737780] transition-transform" :class="statusMenuOpen ? 'rotate-180' : ''" />
								</button>
								<div v-if="statusMenuOpen" class="absolute left-0 right-0 z-20 mt-2 overflow-hidden rounded-xl border border-[#E4E6EA] bg-white p-1.5 shadow-[0_12px_30px_rgba(31,35,45,0.14)]" role="listbox" aria-label="Filter counsellors by status">
									<button v-for="option in statusOptions" :key="option.value" type="button" role="option" :aria-selected="status === option.value" class="flex w-full items-center justify-between rounded-lg px-3 py-2.5 text-left text-sm transition" :class="status === option.value ? 'bg-[#FCE8EB] font-semibold text-[#A10E24]' : 'text-[#44474E] hover:bg-[#F7F7F8]'" @click="chooseStatus(option.value)">
										{{ option.label }}
										<Check v-if="status === option.value" :size="16" class="text-[#C8102E]" />
									</button>
								</div>
							</div>
						</div>
					</div>
				</section>

				<ErrorMessage class="mt-4" :message="counsellors.error || (!showCreate ? saveUser.error : '')" />

				<!-- Counsellor list -->
				<section class="mt-5 overflow-hidden rounded-xl border border-[#E4E6EA] bg-white shadow-[0_1px_2px_rgba(20,25,35,0.03)]">
					<div class="flex flex-wrap items-center justify-between gap-2 border-b border-[#ECEDEF] px-5 py-4">
						<div>
							<h2 class="text-base font-semibold text-[#25272B]">{{ searching ? 'Search results' : status || 'Counsellor accounts' }}</h2>
							<p class="mt-0.5 text-xs text-[#858891]">Removing a counsellor disables their account and preserves their historical records.</p>
						</div>
						<div class="flex items-center gap-2">
							<LoaderCircle v-if="counsellors.loading || saveUser.loading" :size="16" class="animate-spin text-[#858891]" />
							<span v-if="searching || status" class="rounded-full bg-[#F4F5F7] px-2.5 py-1 text-xs font-semibold text-[#62656D]">{{ rows.length }} found</span>
							<span v-else class="rounded-full bg-[#F4F5F7] px-2.5 py-1 text-xs font-semibold text-[#62656D]">{{ rows.length }} total</span>
						</div>
					</div>

					<div v-if="counsellors.loading && !counsellors.data" class="px-5 py-10"><PageLoader /></div>
					<div v-else-if="!rows.length" class="px-5 py-14 text-center">
						<span class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-[#F4F5F7] text-[#858891]"><UsersRound :size="22" /></span>
						<p class="mt-3 text-sm font-semibold text-[#33353A]">{{ searching || status ? 'No matching counsellors' : 'No counsellor accounts yet' }}</p>
						<p class="mx-auto mt-1 max-w-sm text-sm text-[#858891]">{{ searching || status ? 'Try another name, email or status.' : 'Create the first counsellor account to get started.' }}</p>
						<button v-if="!searching && !status" type="button" class="mt-4 inline-flex items-center gap-2 rounded-lg bg-[#C8102E] px-4 py-2 text-sm font-semibold text-white hover:bg-[#A10E24]" @click="showCreate = true"><UserRoundPlus :size="16" /> Create counsellor</button>
					</div>

					<div v-else class="overflow-x-auto">
						<table class="w-full min-w-[760px] text-left">
							<thead><tr class="bg-[#FAFAFB] text-[11px] font-semibold uppercase tracking-wide text-[#858891]"><th class="px-5 py-3">Counsellor</th><th class="px-4 py-3">Email</th><th class="px-4 py-3">Status</th><th class="px-4 py-3">Last login</th><th class="px-5 py-3 text-right">Account</th></tr></thead>
							<tbody class="divide-y divide-[#F0F1F3]">
								<tr v-for="row in rows" :key="row.name" class="transition hover:bg-[#FCFCFD]">
									<td class="px-5 py-3.5">
										<div class="flex items-center gap-3">
											<span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#FCE8EB] text-xs font-bold text-[#B30F2A]" aria-hidden="true">{{ initials(row.full_name) }}</span>
													<router-link :to="{ name: 'ProgrammeSessions', query: { counsellor: row.name } }" class="min-w-0 truncate text-sm font-semibold text-[#33353A] hover:text-[#A10E24] hover:underline">{{ row.full_name }}</router-link>
										</div>
									</td>
									<td class="max-w-[260px] px-4 py-3.5 text-sm text-[#555860]"><span class="block truncate">{{ row.name }}</span></td>
									<td class="px-4 py-3.5"><Badge :label="row.enabled ? 'Active' : 'Inactive'" :theme="row.enabled ? 'green' : 'gray'" /></td>
									<td class="whitespace-nowrap px-4 py-3.5 text-sm text-[#555860]">{{ dateTime(row.last_login) }}</td>
									<td class="px-5 py-3.5 text-right">
										<button v-if="row.enabled" type="button" class="inline-flex items-center gap-1.5 rounded-lg border border-[#D9DBE0] bg-white px-3.5 py-2 text-sm font-semibold text-[#33353A] shadow-sm transition hover:bg-[#F7F7F8] disabled:cursor-wait disabled:opacity-60" :disabled="saveUser.loading" @click="retireCounsellor(row, 'deactivate')"><UserX :size="15" /> Deactivate</button>
										<button v-else type="button" class="inline-flex items-center gap-1.5 rounded-lg border border-[#F0C8CE] bg-[#FFF6F7] px-3.5 py-2 text-sm font-semibold text-[#A10E24] shadow-sm transition hover:bg-[#FCE8EB] disabled:cursor-wait disabled:opacity-60" :disabled="saveUser.loading" @click="retireCounsellor(row, 'remove')"><Trash2 :size="15" /> Remove</button>
									</td>
								</tr>
							</tbody>
						</table>
					</div>

					<div v-if="allRows.length" class="flex flex-wrap items-center justify-between gap-2 border-t border-[#ECEDEF] bg-[#FCFCFD] px-5 py-3">
						<p class="text-xs text-[#737780]">Showing {{ rows.length }} of {{ allRows.length }} counsellor accounts</p>
						<p class="text-xs text-[#858891]">Deactivate first, then remove to retire an account.</p>
					</div>
				</section>
			</template>
		</div>
	</main>
</template>

<script setup>
import { createResource } from "frappe-ui"
import { computed, nextTick, onMounted, onUnmounted, reactive, ref, watch } from "vue"
import { useRoute, useRouter } from "vue-router"
import { ArrowLeft, Ban, BookOpen, CalendarClock, Check, ChevronDown, ChevronsUpDown, ClipboardCheck, ClipboardList, Eye, EyeOff, FileText, HeartPulse, Home, Layers, LifeBuoy, LoaderCircle, Mail, Pencil, Search, Trash2, UserRoundPlus, UsersRound, UserX, Volume2, X } from "lucide-vue-next"
import { fmtDate, fmtDateTime, fmtTime } from "../data/format"
import { backendUrl } from "../data/backend"

const props = defineProps({ kind: { type: String, required: true } })
const route = useRoute()
const router = useRouter()
const kind = computed(() => props.kind)
const client = createResource({ url: "krcti_mhpss.api.oversight.programme_client_detail" })
const counsellors = createResource({ url: "krcti_mhpss.api.oversight.programme_counsellors" })
const saveUser = createResource({
	url: "krcti_mhpss.api.oversight.programme_save_counsellor",
	onSuccess: () => {
		showCreate.value = false
		newUser.first_name = newUser.last_name = newUser.email = newUser.password = ""
		counsellors.submit()
	},
})
const showCreate = ref(false)
const showPassword = ref(false)
const newUser = reactive({ first_name: "", last_name: "", email: "", password: "" })

const editingEmail = ref(false)
const emailDraft = ref("")
const editingYearOfStudy = ref(false)
const yearOfStudyDraft = ref("")
const yearOfStudyError = ref("")
const selectedCounsellor = ref("")
const reviewAction = ref("")
const rejectionReason = ref("")
const baselineActionMessage = ref("")
const baselineStartPath = ref("")
const baselineConsent = ref("")
const emailUpdate = createResource({
	url: "krcti_mhpss.api.baseline_workflow.programme_update_client_email",
	onSuccess(data) { client.data.email = data.email; emailDraft.value = data.email; editingEmail.value = false; baselineActionMessage.value = "Client email updated and recorded." },
})
const yearOfStudyUpdate = createResource({
	url: "krcti_mhpss.api.baseline_workflow.programme_update_client_year_of_study",
	onSuccess(data) {
		client.data.year_of_study = data.year_of_study
		editingYearOfStudy.value = false
		yearOfStudyError.value = ""
	},
	onError(error) { yearOfStudyError.value = error?.messages?.[0] || error?.message || "Could not update year of study." },
})
const baselineStart = createResource({
	url: "krcti_mhpss.api.baseline_workflow.programme_baseline_start",
	onSuccess(data) {
		if (baselineStartPath.value === "declined") { baselineActionMessage.value = "Client’s declined consent has been recorded."; baselineConsent.value = ""; client.submit({ name: client.data.name }) }
		else if (baselineStartPath.value === "staff") router.push({ name: "ProgrammeBaseline", params: { name: client.data.name }, query: { survey: data.survey } })
		else { baselineActionMessage.value = `Baseline form sent to ${data.email} for cycle ${data.cycle}.`; client.submit({ name: client.data.name }) }
	},
})
const baselineReview = createResource({
	url: "krcti_mhpss.api.baseline_workflow.programme_baseline_review",
	onSuccess(data) { reviewAction.value = ""; baselineActionMessage.value = data.review_status === "Verified" ? "Baseline verified and permanently locked." : "Submission rejected. The previous cycle is archived; start another cycle by email or on the client’s behalf."; client.submit({ name: client.data.name }) },
})
const assignment = createResource({
	url: "krcti_mhpss.api.baseline_workflow.programme_assign_counsellor",
	onSuccess(data) { baselineActionMessage.value = `Assigned to ${data.assigned_counsellor}.`; selectedCounsellor.value = ""; client.submit({ name: client.data.name }) },
})

const dateTime = (value) => value ? fmtDateTime(value) : "—"
const issueText = (value) => { try { const parsed = JSON.parse(value); return Array.isArray(parsed) ? parsed.join(", ") : value } catch { return value || "" } }
const joinParts = (parts, sep = " · ") => parts.filter(Boolean).join(sep)
const statusTheme = (status) => ({ Scheduled: "blue", Completed: "green", Cancelled: "gray" })[status] || "gray"
const entryBar = (entry) => entry.overdue ? "border-l-[#A10E24]" : ({ Scheduled: "border-l-[#1B4DB1]", Completed: "border-l-[#146C3A]", Cancelled: "border-l-[#D5D8DE]" })[entry.status] || "border-l-[#D5D8DE]"
const entryIconTone = (entry) => entry.overdue ? "bg-[#FBE0E4] text-[#A10E24]" : ({ Scheduled: "bg-[#E0EAFD] text-[#1B4DB1]", Completed: "bg-[#DCF3E4] text-[#146C3A]", Cancelled: "bg-[#E4E6EA] text-[#3A3F47]" })[entry.status] || "bg-[#E4E6EA] text-[#3A3F47]"
const initials = (value) => {
	const parts = String(value || "").trim().split(/\s+/).filter(Boolean)
	if (!parts.length) return "?"
	return (parts[0][0] + (parts.length > 1 ? parts[parts.length - 1][0] : "")).toUpperCase()
}

// ---- Client detail ----
const clientInfo = computed(() => {
	const c = client.data || {}
	const hasDisability = c.disability_status === true || c.disability_status === 1 || c.disability_status === "1" || c.disability_status === "Yes"
	const disabilityKnown = c.disability_status !== undefined && c.disability_status !== null && c.disability_status !== ""
	return [
		{ label: "Cohort", value: c.cohort ? `Cohort ${c.cohort}` : "—" },
		{ label: "Phone", value: c.phone_number },
		{ label: "Email", value: c.email },
		{ label: "Date of birth", value: c.date_of_birth || "Not recorded" },
		{ label: "Age", value: c.age },
		{ label: "Sex", value: c.gender },
		{ label: "Has a disability?", value: disabilityKnown ? hasDisability ? "Yes" : "No" : "Not filled" },
		{ label: "Disability type", value: hasDisability ? c.disability_type || "Not filled" : disabilityKnown ? "Not applicable" : "Not filled" },
		{ label: "Institution", value: c.institution },
		{ label: "Course of study", value: c.course_programme || c.study_program },
		{ label: "Year of study", value: c.year_of_study, editable: true },
		{ label: "Study area", value: c.study_program },
		{ label: "Client programme", value: c.study_programme },
		{ label: "Counsellor", value: c.assigned_counsellor_name || c.assigned_counsellor },
		{ label: "Referral source", value: joinParts([c.referral_source, c.referral_source_other], " — ") },
	]
})

const activeTab = ref("history")
const historyFilter = ref("all")
const history = computed(() => client.data?.case_history || [])
const baselineSurvey = computed(() => client.data?.baseline_survey || null)
const baselineCycles = computed(() => client.data?.baseline_surveys || [])
const baselineVerified = computed(() => baselineSurvey.value?.review_status === "Verified")
const baselineAwaitingReview = computed(() => baselineSurvey.value?.review_status === "Awaiting Review")
const baselineWaitingClient = computed(() => baselineSurvey.value?.review_status === "Pending Client" && baselineSurvey.value?.status === "Pending")
const baselineCanStart = computed(() => (!baselineSurvey.value && !client.data?.assigned_counsellor) || (baselineSurvey.value?.review_status === "Rejected" && !client.data?.assigned_counsellor))
const baselineConsentValue = computed({
	get: () => baselineWaitingClient.value ? (baselineConsent.value || baselineSurvey.value?.consent || "") : baselineConsent.value,
	set: (value) => { baselineConsent.value = value },
})

function beginYearOfStudyEdit() {
	yearOfStudyDraft.value = client.data?.year_of_study ? String(client.data.year_of_study) : ""
	yearOfStudyError.value = ""
	editingYearOfStudy.value = true
}

function saveYearOfStudy() {
	const year = Number(yearOfStudyDraft.value)
	if (!Number.isInteger(year) || year < 1 || year > 99) {
		yearOfStudyError.value = "Enter a whole-number year from 1 to 99."
		return
	}
	yearOfStudyError.value = ""
	yearOfStudyUpdate.submit({ client: client.data.name, year_of_study: year })
}
const baselineStatusLabel = computed(() => baselineSurvey.value?.review_status === "Pending Client" ? "Awaiting client submission" : baselineSurvey.value?.review_status === "Awaiting Review" ? "Submitted · awaiting review" : baselineSurvey.value?.review_status === "Verified" ? "Verified and locked" : baselineSurvey.value?.review_status === "Rejected" ? "Rejected" : baselineSurvey.value?.status || "Not yet submitted")
const baselineStatusTone = computed(() => ({ "Verified": "bg-[#DCF3E4] text-[#146C3A]", "Awaiting Review": "bg-[#FFF4E5] text-[#8A5200]", "Pending Client": "bg-[#E0EAFD] text-[#1B4DB1]", "Rejected": "bg-[#FBE0E4] text-[#A10E24]" })[baselineSurvey.value?.review_status] || "bg-[#E4E6EA] text-[#3A3F47]")
const activeCounsellors = computed(() => (counsellors.data || []).filter((person) => person.enabled))

const mainTabs = computed(() => [
	{ key: "history", label: "Case history", icon: ClipboardList, badge: history.value.length },
	{ key: "survey", label: "Baseline survey", icon: FileText, badge: baselineSurvey.value ? "Done" : "None" },
])

const summaryCards = computed(() => [
	{ label: "Total sessions", value: history.value.length, icon: Layers, tone: "bg-[#F4F5F7] text-[#62656D]" },
	{ label: "Completed", value: history.value.filter((e) => e.status === "Completed").length, icon: ClipboardCheck, tone: "bg-[#DCF3E4] text-[#146C3A]" },
	{ label: "Scheduled", value: history.value.filter((e) => e.status === "Scheduled" && !e.overdue).length, icon: CalendarClock, tone: "bg-[#E0EAFD] text-[#1B4DB1]" },
	{ label: "Overdue", value: history.value.filter((e) => e.overdue).length, icon: Ban, tone: "bg-[#FBE0E4] text-[#A10E24]" },
])

// ---- Baseline survey ----
const surveyValue = (value) => {
	if (Array.isArray(value)) return value.join(", ")
	if (typeof value === "string") {
		try {
			const parsed = JSON.parse(value)
			if (Array.isArray(parsed)) return parsed.join(", ")
		} catch {}
	}
	return value
}
const displayBaselineAnswer = (value) => value === undefined || value === null || value === "" ? "Not filled" : value
function archivedBaselineRows(survey) {
	const rows = [
		["Consent decision", survey.consent],
		["If you do not consent, please tell us why (optional).", survey.declined_reason],
		["How would you rate your current emotional and psychological wellbeing?", survey.wellbeing_self_rating || ""],
		["In the past two weeks, how often have you experienced significant stress, anxiety, low mood, or difficulty concentrating?", survey.stress_frequency],
		["What are your main current concerns?", [surveyValue(survey.main_concerns), survey.main_concerns_other ? `Other: ${survey.main_concerns_other}` : ""].filter(Boolean).join(" · ")],
		["Do you have someone you can rely on when facing challenges?", survey.support_availability],
		["How would you rate your ability to cope with stress?", survey.coping_ability],
		["When you feel stressed or upset, which best describes how you usually cope?", survey.coping_behaviour],
		["Have you ever participated in a Mental Health and Psychosocial support session before?", survey.prior_mhpss_participation],
		["9. If yes, how would you describe the experience?", survey.prior_mhpss_participation === "No" ? "Not applicable" : survey.prior_mhpss_experience],
		["What other coping mechanism do you use?", survey.coping_behaviour_other],
		["What type of support would be most helpful to you?", survey.preferred_support_type],
		["Would you be interested in receiving MHPSS support during the programme?", yesNo(survey.interest_in_support)],
		["Would you be willing to take part in voluntary follow-up during the programme?", yesNo(survey.willingness_for_followup)],
		["What is your current marital status?", survey.marital_status], ["Do you have a child or children?", survey.has_children],
		["How many children do you have?", survey.number_of_children], ["What are the ages of your children?", survey.children_ages],
		["Family status", survey.family_status], ["Have you been abandoned or neglected by your family?", survey.family_abandonment_neglect],
		["Have you been a victim of domestic abuse?", survey.domestic_abuse_victim], ["How many people depend on you for financial or other support?", survey.dependants],
		["Have you been affected by conflict or a disaster?", survey.conflict_exposure],
		["Exposure details", survey.exposure_details],
		["What are your main goals, dreams, or plans for your future?", survey.future_goals],
		["Is there anything else you would like the MHPSS team to know about your wellbeing or support needs?", survey.additional_support_needs],
	]
	return rows.map(([question, value]) => [question, displayBaselineAnswer(value)])
}
const wellbeingScore = computed(() => {
	return baselineSurvey.value?.wellbeing_self_rating || null
})
const wellbeingProgress = computed(() => {
	const levels = ["Bad", "Fair", "Good", "Very good", "Excellent"]
	const index = levels.indexOf(wellbeingScore.value)
	return index < 0 ? null : (index + 1) * 20
})
const concernList = computed(() => {
	const raw = baselineSurvey.value?.main_concerns
	if (!raw) return []
	if (Array.isArray(raw)) return raw
	try {
		const parsed = JSON.parse(raw)
		if (Array.isArray(parsed)) return parsed
	} catch {}
	return String(raw).split(",").map((s) => s.trim()).filter(Boolean)
})
const yesNo = (value) => value === undefined || value === null || value === "" ? "" : (value ? "Yes" : "No")
const surveyGroups = computed(() => {
	const s = baselineSurvey.value || {}
	const groups = [
		{ title: "Background", icon: Home, rows: [
			["Consent decision", s.consent],
			["What is your current marital status?", s.marital_status],
			["Do you have a child or children?", s.has_children],
			["How many children do you have?", s.number_of_children],
			["What are the ages of your children?", s.children_ages],
			["Family status", s.family_status],
			["Have you been abandoned or neglected by your family?", s.family_abandonment_neglect],
			["Have you been a victim of domestic abuse?", s.domestic_abuse_victim],
			["How many people depend on you for financial or other support?", s.dependants],
			["Have you been affected by conflict or a disaster?", [s.conflict_exposure, s.exposure_details].filter(Boolean).join(": "), true],
		] },
		{ title: "Coping & wellbeing", icon: HeartPulse, rows: [
			["In the past two weeks, how often have you experienced significant stress, anxiety, low mood, or difficulty concentrating?", s.stress_frequency],
			["How would you rate your ability to cope with stress?", s.coping_ability],
			["When you feel stressed or upset, which best describes how you usually cope?", s.coping_behaviour],
			["Have you ever participated in a Mental Health and Psychosocial support session before?", s.prior_mhpss_participation],
			["9. If yes, how would you describe the experience?", s.prior_mhpss_participation === "No" ? "Not applicable" : s.prior_mhpss_experience, true],
			["What other coping mechanism do you use?", s.coping_behaviour_other],
			["What are your main goals, dreams, or plans for your future?", s.future_goals, true],
		] },
		{ title: "Support", icon: LifeBuoy, rows: [
			["Do you have someone you can rely on when facing challenges?", s.support_availability],
			["Would you be interested in receiving MHPSS support during the programme?", yesNo(s.interest_in_support)],
			["Would you be willing to take part in voluntary follow-up during the programme?", yesNo(s.willingness_for_followup)],
			["What type of support would be most helpful to you?", s.preferred_support_type, true],
			["Is there anything else you would like the MHPSS team to know about your wellbeing or support needs?", s.additional_support_needs, true],
		] },
	]
	return groups.map((group) => ({
		...group,
		rows: group.rows.map(([label, value, wide]) => [label, displayBaselineAnswer(value), wide]),
	}))
})

// ---- Case history ----
const historyTabs = computed(() => [
	{ key: "all", label: "All", count: history.value.length },
	{ key: "Completed", label: "Completed", count: history.value.filter((e) => e.status === "Completed").length },
	{ key: "Overdue", label: "Overdue", count: history.value.filter((e) => e.overdue).length },
	{ key: "Scheduled", label: "Scheduled", count: history.value.filter((e) => e.status === "Scheduled" && !e.overdue).length },
	{ key: "Cancelled", label: "Cancelled", count: history.value.filter((e) => e.status === "Cancelled").length },
])
const filteredHistory = computed(() => historyFilter.value === "all" ? history.value : historyFilter.value === "Overdue" ? history.value.filter((e) => e.overdue) : history.value.filter((e) => e.status === historyFilter.value && !e.overdue))
const hasBody = (entry) => entry.status === "Completed" || entry.referral_history?.length || entry.management_history?.length

const openEntries = ref(new Set())
const isOpen = (entry) => openEntries.value.has(entry.name)
function toggleEntry(name) {
	const next = new Set(openEntries.value)
	next.has(name) ? next.delete(name) : next.add(name)
	openEntries.value = next
}
const expandableIds = computed(() => filteredHistory.value.filter(hasBody).map((e) => e.name))
const allOpen = computed(() => expandableIds.value.length > 0 && expandableIds.value.every((id) => openEntries.value.has(id)))
function toggleAll() {
	openEntries.value = allOpen.value ? new Set() : new Set(expandableIds.value)
}

function entryDetails(entry) {
	const items = [
		{ label: "Mode of counselling", value: entry.mode_of_contact },
		{ label: "Session details", value: entry.session_details, wide: true },
		{ label: "Challenges experienced by the participant / scholar", value: entry.participant_challenges, wide: true },
		{ label: "Challenges experienced by the counsellor", value: entry.counsellor_challenges, wide: true },
		{ label: "Presenting issues", value: issueText(entry.presenting_issues) },
		{ label: "Issue subclassifications", value: entry.issue_subclassifications, wide: true },
		{ label: "Interventions applied", value: entry.interventions_applied, wide: true },
		{ label: "Referrals made", value: entry.referrals_made, wide: true },
		{ label: "Urgency level", value: entry.urgency_level },
		{ label: "Risk assessment", value: entry.risk_assessment, wide: true },
		{ label: "Follow-up needed", value: entry.needs_follow_up },
		{ label: "Follow-up plan", value: entry.follow_up_plan, wide: true },
		{ label: "Client wellbeing", value: entry.followup_wellbeing_rating },
		{ label: "Stress frequency", value: entry.followup_stress_frequency },
		{ label: "New presenting issues?", value: entry.followup_new_presenting_issues },
		{ label: "New issues or stressors?", value: entry.followup_new_issues_present },
		{ label: "New issues or stressors", value: entry.followup_new_issues, wide: true },
		{ label: "Evident changes?", value: entry.followup_evident_changes_present },
		{ label: "Evident changes", value: entry.followup_evident_changes, wide: true },
		{ label: "Goals or issues discussed last time", value: entry.followup_goals_discussed, wide: true },
		{ label: "Progress on previous goals", value: entry.progress_previous_goals, wide: true },
		{ label: "Challenges or setbacks", value: entry.followup_challenges, wide: true },
		{ label: "Coping skills or supports", value: entry.followup_coping_support, wide: true },
		{ label: "Effectiveness of supports", value: entry.followup_support_effectiveness, wide: true },
		{ label: "Additional support needed", value: entry.followup_additional_support, wide: true },
		{ label: "Mood and affect", value: entry.followup_mood_affect },
		{ label: "Other mood or affect", value: entry.followup_mood_other, wide: true },
		{ label: "Engagement level", value: entry.followup_engagement_level },
		{ label: "Risk concerns", value: entry.followup_risk_concerns },
		{ label: "Counsellor observations", value: entry.counsellor_observations, wide: true },
		{ label: "Recommendations", value: entry.followup_recommendations, wide: true },
		{ label: "Key takeaways or interventions", value: entry.followup_takeaways, wide: true },
		{ label: "Focus for next session", value: entry.next_session_focus, wide: true },
		{ label: "Follow-up action", value: entry.followup_action, wide: true },
	]
	return items.map((item) => ({ ...item, value: displaySessionValue(item.value) })).filter((item) => item.value)
}

function displaySessionValue(value) {
	if (value === null || value === undefined) return ""
	if (Array.isArray(value)) return value.map(displaySessionValue).filter(Boolean).join(", ")
	const text = String(value).trim()
	if (!text || text === "[]" || text === "{}") return ""
	try {
		const parsed = JSON.parse(text)
		if (Array.isArray(parsed)) return parsed.map(displaySessionValue).filter(Boolean).join(", ")
	} catch {}
	return text
}

// ---- Counsellor management ----
const term = ref("")
const status = ref("")
const statusMenuOpen = ref(false)
const statusOptions = [
	{ label: "All statuses", value: "" },
	{ label: "Active", value: "Active" },
	{ label: "Inactive", value: "Inactive" },
]
const selectedStatus = computed(() => statusOptions.find((option) => option.value === status.value) || statusOptions[0])
const chooseStatus = (value) => {
	status.value = value
	statusMenuOpen.value = false
}
const searching = computed(() => term.value.trim().length > 0)
const allRows = computed(() => counsellors.data || [])
const rows = computed(() => {
	const q = term.value.trim().toLowerCase()
	return allRows.value.filter((row) => {
		if (status.value === "Active" && !row.enabled) return false
		if (status.value === "Inactive" && row.enabled) return false
		if (!q) return true
		return [row.full_name, row.name].some((value) => (value || "").toLowerCase().includes(q))
	})
})

function onOutsideClick(event) {
	if (!event.target.closest('[aria-haspopup="listbox"]') && !event.target.closest('[role="listbox"]')) statusMenuOpen.value = false
}
onMounted(() => document.addEventListener("click", onOutsideClick))
onUnmounted(() => document.removeEventListener("click", onOutsideClick))

function load() {
	if (kind.value === "client") {
		activeTab.value = route.query.tab === "survey" ? "survey" : "history"
		historyFilter.value = "all"
		openEntries.value = new Set()
		client.submit({ name: route.params.name })
		counsellors.submit()
	}
	if (kind.value === "counsellors") counsellors.submit()
}
watch([kind, () => route.params.name, () => route.query.tab], load, { immediate: true })
watch([() => client.data, () => route.query.session], async ([data, session]) => {
	if (kind.value !== "client" || !data || !session) return
	const entry = data.case_history?.find((item) => item.name === session)
	if (!entry) return
	activeTab.value = "history"
	historyFilter.value = "all"
	openEntries.value = new Set([entry.name])
	await nextTick()
	document.getElementById(`case-entry-${entry.name}`)?.scrollIntoView?.({ behavior: "smooth", block: "center" })
}, { immediate: true })

function beginEmailEdit() { emailDraft.value = client.data?.email || ""; editingEmail.value = true }
function saveClientEmail() {
	if (emailDraft.value.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(emailDraft.value.trim())) return
	emailUpdate.submit({ client: client.data.name, email: emailDraft.value.trim() })
}
function startBaseline(path) {
	baselineActionMessage.value = ""
	baselineStartPath.value = path
	const consent = baselineConsentValue.value || baselineSurvey.value?.consent || ""
	baselineStart.submit({ client: client.data.name, path: path === "declined" ? "staff" : path, consent, record_declined: path === "declined" && consent === "Declined" ? 1 : 0 })
}
function submitBaselineReview() {
	baselineReview.submit({ client: client.data.name, survey: baselineSurvey.value.name, action: reviewAction.value, reason: rejectionReason.value })
}
function assignCounsellor() {
	assignment.submit({ client: client.data.name, counsellor: selectedCounsellor.value })
}

function createCounsellor() { saveUser.submit({ ...newUser, action: "create" }) }
function retireCounsellor(row, action) {
	if (window.confirm(`${action === "deactivate" ? "Deactivate" : "Remove"} ${row.full_name}? Their history will remain available.`)) saveUser.submit({ user: row.name, action })
}
</script>

<style scoped>
.field { display: block; min-height: 44px; width: 100%; border: 1px solid #d9dbe0; border-radius: 10px; background: #fff; padding: 10px 12px; font-family: inherit; font-size: 14px; line-height: 20px; color: #33353a; transition: border-color 0.15s, box-shadow 0.15s; }
.field::placeholder { color: #a0a2a8; }
.field:hover { border-color: #bfc2c8; }
.field:focus { outline: none; border-color: #c8102e; box-shadow: 0 0 0 3px rgba(200, 16, 46, 0.12); }

.primary, .secondary { display: inline-flex; min-height: 42px; align-items: center; justify-content: center; border-radius: 10px; padding: 0 18px; font-size: 14px; font-weight: 600; transition: background 0.15s, border-color 0.15s; }
.primary { background: #c8102e; color: #fff; }
.primary:hover:not(:disabled) { background: #a10e24; }
.primary:disabled { opacity: 0.6; cursor: wait; }
.secondary { border: 1px solid #d9dbe0; background: #fff; color: #33353a; }
.secondary:hover { background: #f7f7f8; }
</style>
