<template>
  <main class="min-h-[calc(100vh-72px)] bg-[#F4F5F7] px-4 py-6 font-[Inter,system-ui,sans-serif] text-[#2B2F36] sm:px-6 lg:px-8 lg:py-8">
    <div class="mx-auto max-w-[1440px]">

      <!-- ============ Header ============ -->
      <div class="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p class="text-sm font-medium text-[#737780]">{{ todayLabel }}</p>
          <h1 class="mt-1 text-2xl font-semibold tracking-tight text-[#25272B] sm:text-[28px]">
            {{ data?.scope === "WoC" ? "WoC Programme Dashboard" : "KRCTI PM Dashboard" }}
          </h1>
          <p class="mt-1 text-sm text-[#737780]">{{ data?.scope === "WoC" ? "WoC Scholarship Fund aggregate service monitoring" : "Service delivery across KRCTI counsellors" }}</p>
        </div>
        <span v-if="syncedAt" class="no-print inline-flex w-fit items-center gap-2 self-start rounded-full bg-white px-3 py-1.5 text-xs font-medium text-[#62656D] shadow-[0_1px_2px_rgba(20,25,35,0.04)] ring-1 ring-[#E4E6EA] sm:self-auto">
          <span class="h-1.5 w-1.5 rounded-full bg-[#1F9D55]"></span>Last updated {{ syncedAt }}
        </span>
      </div>

      <ErrorMessage class="mt-4" :message="summary.error" />
      <PageLoader v-if="summary.loading && !data" />

      <template v-if="data">
        <!-- ============ Headline figures ============ -->
        <div class="mt-6 grid grid-cols-1 gap-3 transition-opacity sm:grid-cols-2 xl:grid-cols-4" :class="summary.loading ? 'opacity-60' : ''" aria-label="Headline figures">
          <router-link
            v-for="t in tiles"
            :key="t.label"
            :to="t.to"
            class="group rounded-xl border border-[#E4E6EA] bg-white p-5 shadow-[0_1px_2px_rgba(20,25,35,0.03)] transition hover:-translate-y-0.5 hover:border-[#D7A0AA] hover:shadow-[0_6px_16px_-8px_rgba(20,25,35,0.18)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#C8102E]/30"
          >
            <div class="flex items-start justify-between gap-3">
              <span class="text-sm font-medium text-[#737780]">{{ t.label }}</span>
              <span class="flex h-10 w-10 items-center justify-center rounded-xl" :class="t.tile"><component :is="t.icon" :size="18" /></span>
            </div>
            <p class="mt-4 text-[30px] font-semibold leading-none tracking-tight tabular-nums text-[#25272B]">{{ t.value }}</p>
            <p class="mt-3 flex items-center gap-1 text-xs font-medium text-[#858891] group-hover:text-[#A10E24]">
              {{ t.hint }}
              <ArrowUpRight :size="13" class="transition group-hover:-translate-y-px group-hover:translate-x-px" />
            </p>
          </router-link>
        </div>

        <!-- ============ A. Programme records ============ -->
        <div class="sec-label">A. Programme records</div>
        <div class="grid items-stretch gap-5 xl:grid-cols-2">
          <!-- Scholar profiles -->
          <section class="card flex flex-col overflow-hidden">
            <div class="card-head shrink-0"><div><h2 class="card-title">Baseline scholar profiles</h2><p class="card-sub">Cohort, age, course and college · select a scholar to view their form</p></div><span class="score-pill">{{ data.baseline_profiles?.length || 0 }} scholars</span></div>
            <div v-if="data.baseline_profiles?.length" class="max-h-[420px] min-h-0 flex-1 overflow-auto">
              <table class="w-full min-w-[700px] text-left text-sm">
                <thead>
                  <tr class="text-[11px] font-semibold uppercase tracking-wide text-[#858891]">
                    <th class="sticky top-0 z-10 bg-[#FAFAFB] px-5 py-3">Scholar</th>
                    <th class="sticky top-0 z-10 bg-[#FAFAFB] px-3 py-3">Cohort</th>
                    <th class="sticky top-0 z-10 bg-[#FAFAFB] px-3 py-3">Age</th>
                    <th class="sticky top-0 z-10 bg-[#FAFAFB] px-3 py-3">Gender</th>
                    <th class="sticky top-0 z-10 bg-[#FAFAFB] px-3 py-3">College</th>
                    <th class="sticky top-0 z-10 bg-[#FAFAFB] px-5 py-3">Course</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-[#F0F1F3]">
                  <tr v-for="scholar in data.baseline_profiles" :key="scholar.name" class="transition hover:bg-[#FCFCFD]">
                    <td class="px-5 py-3">
                      <router-link :to="{ name: 'ProgrammeClientDetail', params: { name: scholar.name } }" class="flex w-fit items-center gap-3 rounded-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#C8102E]/30">
                        <span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[#FCE8EB] text-[11px] font-semibold text-[#B30F2A]">{{ initials(scholar.full_name || scholar.scholar_code) }}</span>
                        <span class="min-w-0">
                          <span class="block font-semibold text-[#B30F2A] hover:underline">{{ scholar.scholar_code || scholar.full_name }}</span>
                          <span class="block truncate text-xs text-[#858891]">{{ scholar.full_name }}</span>
                        </span>
                      </router-link>
                    </td>
                    <td class="px-3 py-3"><span v-if="scholar.cohort" class="rounded-md bg-[#F4F5F7] px-2 py-0.5 text-xs font-semibold text-[#555860]">{{ scholar.cohort }}</span><span v-else class="text-[#858891]">—</span></td>
                    <td class="px-3 py-3 tabular-nums text-[#555860]">{{ scholar.age ?? '—' }}</td>
                    <td class="px-3 py-3 text-[#555860]">{{ scholar.gender || '—' }}</td>
                    <td class="px-3 py-3 text-[#555860]">{{ scholar.institution || '—' }}</td>
                    <td class="px-5 py-3 text-[#555860]">{{ scholar.course || '—' }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
            <div v-else class="flex flex-1 flex-col items-center justify-center px-5 py-12 text-center">
              <Users class="mx-auto text-[#B9BBC1]" :size="25" />
              <p class="mt-3 text-sm font-medium text-[#555860]">No scholar profiles recorded</p>
            </div>
          </section>

          <!-- Session activity -->
          <section class="card flex flex-col overflow-hidden">
            <div class="card-head shrink-0"><div><h2 class="card-title">Session activity</h2><p class="card-sub">Completed sessions · cumulative across the programme</p></div><span class="score-pill">{{ data.cumulative_sessions ?? 0 }} cumulative</span></div>
            <div class="max-h-[420px] min-h-0 flex-1 overflow-auto">
              <div class="px-5 pb-1 pt-4"><h3 class="mini-label">Sessions per month</h3></div>
              <div v-if="monthRows.length" class="px-5 pb-5 pt-2">
                <div class="col-grid flex h-36 items-end gap-2 border-b border-[#ECEDEF] px-1">
                  <div v-for="row in monthRows" :key="row.key" class="group flex h-full min-w-0 flex-1 flex-col items-center justify-end" :title="`${row.key}: ${row.count}`">
                    <span class="mb-1 text-[11px] font-semibold tabular-nums text-[#555860]">{{ row.count }}</span>
                    <span class="col-bar w-full max-w-[40px] rounded-t-md bg-[#C8102E] transition group-hover:bg-[#A10E24]" :style="{ '--h': `${Math.max(4, Math.round((row.count / maxMonth) * 100))}%` }"></span>
                  </div>
                </div>
                <div class="mt-2 flex gap-2 px-1">
                  <span v-for="row in monthRows" :key="row.key" class="min-w-0 flex-1 truncate text-center text-[11px] text-[#858891]">{{ row.label }}</span>
                </div>
              </div>
              <p v-else class="px-5 pb-5 text-sm text-[#858891]">No completed sessions recorded.</p>

              <div class="border-y border-[#ECEDEF] bg-[#FAFAFB] px-5 py-2.5"><h3 class="mini-label">Sessions per scholar</h3></div>
              <ul class="divide-y divide-[#F0F1F3]">
                <li v-for="row in data.sessions_by_scholar || []" :key="row.client_id" class="flex items-center justify-between gap-3 px-5 py-2.5 text-sm transition hover:bg-[#FCFCFD]">
                  <router-link :to="{ name: 'ProgrammeClientDetail', params: { name: row.client_id } }" class="font-medium text-[#B30F2A] hover:underline">{{ row.scholar_code }}</router-link>
                  <span class="rounded-md bg-[#F4F5F7] px-2 py-0.5 text-xs font-semibold tabular-nums text-[#555860]">{{ row.sessions }} {{ row.sessions === 1 ? 'session' : 'sessions' }}</span>
                </li>
                <li v-if="!(data.sessions_by_scholar || []).length" class="px-5 py-4 text-sm text-[#858891]">No scholar sessions recorded.</li>
              </ul>
            </div>
          </section>
        </div>

        <!-- Session breakdowns -->
        <div class="mt-5 grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          <section v-for="group in dashboardSessionGroups" :key="group.title" class="card overflow-hidden">
            <div class="card-head"><div><h2 class="card-title">{{ group.title }}</h2><p class="card-sub">Cumulative completed sessions</p></div></div>
            <div v-if="groupRows(group).length" class="max-h-[300px] space-y-3.5 overflow-y-auto p-5">
              <div v-for="row in groupRows(group)" :key="row.label" class="flex items-center gap-3 text-xs">
                <span class="w-28 shrink-0 truncate text-[#555860]" :title="row.label">{{ row.label }}</span>
                <div class="h-3 flex-1 overflow-hidden rounded bg-[#ECEAE4]"><div class="bar-fill h-full rounded" :style="{ '--w': `${row.width}%`, background: group.color }"></div></div>
                <strong class="w-14 text-right tabular-nums">{{ group.percent ? `${row.pct}%` : row.n }}</strong>
              </div>
            </div>
            <div v-else class="px-5 py-10 text-center">
              <ClipboardCheck class="mx-auto text-[#B9BBC1]" :size="25" />
              <p class="mt-3 text-sm font-medium text-[#555860]">No session data recorded</p>
            </div>
          </section>
        </div>

        <!-- Counsellor observation summary -->
        <section class="card mt-5 overflow-hidden">
          <div class="card-head"><div><h2 class="card-title">Counsellor observation summary</h2><p class="card-sub">Percentages of recorded structured follow-up responses; blank answers are excluded.</p></div></div>
          <div class="grid gap-4 p-5 md:grid-cols-3">
            <article v-for="item in observationSummaries" :key="item.field" class="rounded-xl border border-[#ECEDEF] bg-[#FAFAFB] p-4">
              <div class="flex items-baseline justify-between gap-3">
                <h3 class="text-sm font-semibold text-[#33353A]">{{ item.label }}</h3>
                <span class="shrink-0 text-xs text-[#858891]">{{ item.responses }} responses</span>
              </div>
              <template v-if="item.responses">
                <div class="mt-3 flex h-5 gap-0.5 overflow-hidden rounded-md bg-[#ECEAE4]">
                  <span v-for="seg in obsSegments(item)" :key="seg.answer" class="stack-seg h-full" :style="{ width: `${seg.percent}%`, background: seg.color }" :title="`${seg.answer}: ${seg.percent}%`"></span>
                </div>
                <ul class="mt-3 space-y-1.5">
                  <li v-for="seg in obsSegments(item)" :key="seg.answer" class="flex items-center justify-between gap-2 text-xs">
                    <span class="flex min-w-0 items-center gap-2"><i class="h-2.5 w-2.5 shrink-0 rounded-sm" :style="{ background: seg.color }"></i><span class="truncate text-[#555860]">{{ seg.answer }}</span></span>
                    <strong class="shrink-0 tabular-nums">{{ seg.percent }}%</strong>
                  </li>
                </ul>
              </template>
              <p v-else class="mt-3 text-xs text-[#858891]">No responses recorded.</p>
            </article>
            <p v-if="!observationSummaries.length" class="col-span-full py-6 text-center text-sm text-[#858891]">No observations recorded.</p>
          </div>
          <p class="border-t border-[#ECEDEF] bg-[#FCFCFD] px-5 py-3 text-xs text-[#737780]">The app does not map these structured fields to form question numbers 5a–5c, so they are identified by their actual form labels.</p>
        </section>

        <!-- ============ B. Service delivery ============ -->
        <div class="sec-label">B. Service delivery</div>
        <div class="space-y-5 transition-opacity" :class="summary.loading ? 'opacity-60' : ''">

          <!-- Row 1: By counsellor | Trends + Appointments -->
          <div class="grid items-stretch gap-5 xl:grid-cols-[minmax(0,1.55fr)_minmax(320px,0.9fr)]">

            <!-- Left: By counsellor (fills the height set by the right column, scrolls inside) -->
            <div class="min-w-0 xl:relative">
              <section
                v-if="data.by_counsellor"
                id="counsellor-performance"
                ref="counsellorSection"
                class="card flex max-h-[520px] flex-col overflow-hidden transition-shadow xl:absolute xl:inset-0 xl:max-h-none"
                :class="focusCounsellors ? '!border-[#C8102E] ring-2 ring-[#C8102E]/20 shadow-md' : ''"
              >
                <div class="card-head shrink-0">
                  <div>
                    <h2 class="card-title">By counsellor</h2>
                    <p class="card-sub">Caseload and session activity</p>
                  </div>
                  <router-link :to="{ name: 'ProgrammeSessions' }" class="no-print text-sm font-semibold text-[#B30F2A] hover:underline">View all sessions</router-link>
                </div>
                <div class="min-h-0 flex-1 overflow-auto">
                  <table class="w-full min-w-[640px] text-left text-sm">
                    <thead>
                      <tr class="text-[11px] font-semibold uppercase tracking-wide text-[#858891]">
                        <th class="sticky top-0 z-10 whitespace-nowrap bg-[#FAFAFB] px-5 py-3">Counsellor</th>
                        <th class="sticky top-0 z-10 whitespace-nowrap bg-[#FAFAFB] px-3 py-3">Active caseload</th>
                        <th class="sticky top-0 z-10 whitespace-nowrap bg-[#FAFAFB] px-3 py-3">Delivery</th>
                        <th class="sticky top-0 z-10 whitespace-nowrap bg-[#FAFAFB] px-3 py-3">Completed</th>
                        <th class="sticky top-0 z-10 whitespace-nowrap bg-[#FAFAFB] px-3 py-3">Upcoming</th>
                        <th class="sticky top-0 z-10 whitespace-nowrap bg-[#FAFAFB] px-5 py-3">Overdue</th>
                      </tr>
                    </thead>
                    <tbody class="divide-y divide-[#F0F1F3]">
                      <tr v-for="r in data.by_counsellor" :key="r.counsellor" class="transition hover:bg-[#FCFCFD]">
                        <td class="px-5 py-3.5">
                          <router-link
                            :to="{ name: 'ProgrammeSessions', query: { counsellor: r.counsellor_id } }"
                            class="flex w-fit items-center gap-3 rounded-md hover:text-[#B30F2A] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#C8102E]/30"
                          >
                            <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#FCE8EB] text-xs font-semibold text-[#B30F2A]">{{ initials(r.counsellor) }}</span>
                            <span class="whitespace-nowrap font-medium text-[#33353A] hover:underline">{{ r.counsellor }}</span>
                          </router-link>
                        </td>
                        <td class="px-3 py-3.5 tabular-nums text-[#555860]">{{ r.active_caseload }}</td>
                        <td class="px-3 py-3.5">
                          <div class="flex items-center gap-2.5">
                            <div class="h-2 w-24 overflow-hidden rounded-full bg-[#EEF0F3]">
                              <div class="h-full rounded-full transition-[width] duration-500" :class="deliveryColor(r)" :style="{ width: `${delivery(r)}%` }"></div>
                            </div>
                            <span class="w-9 text-[13px] font-semibold tabular-nums text-[#3A3F47]">{{ delivery(r) }}%</span>
                          </div>
                        </td>
                        <td class="px-3 py-3.5 tabular-nums text-[#555860]">{{ r.completed_in_range }}</td>
                        <td class="px-3 py-3.5 tabular-nums text-[#555860]">{{ r.upcoming }}</td>
                        <td class="px-5 py-3.5">
                          <Badge v-if="r.overdue" :label="String(r.overdue)" theme="red" />
                          <span v-else class="tabular-nums text-[#858891]">0</span>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <p class="shrink-0 border-t border-[#ECEDEF] bg-[#FCFCFD] px-5 py-3 text-xs text-[#737780]">Delivery = completed ÷ (completed + upcoming + overdue) in this period.</p>
              </section>
            </div>

            <!-- Right: Appointment trends + Appointments by status -->
            <div class="min-w-0 space-y-5">

              <!-- Appointment trends -->
              <section class="card overflow-hidden">
                <div class="card-head">
                  <div>
                    <h2 class="card-title">Appointment trends</h2>
                    <p class="card-sub">Appointments by date, all statuses</p>
                  </div>
                  <span class="score-pill">{{ trendTotal }} in total</span>
                </div>
                <div v-if="trendRows.length" class="p-5">
                  <div class="h-[270px]"><Bar :data="trendChart" :options="trendOptions" /></div>
                </div>
                <div v-else class="px-5 py-12 text-center">
                  <CalendarDays class="mx-auto text-[#B9BBC1]" :size="25" />
                  <p class="mt-3 text-sm font-medium text-[#555860]">No appointments in this period</p>
                </div>
              </section>

              <!-- Appointments by status -->
              <section class="card overflow-hidden">
                <div class="card-head">
                  <div>
                    <h2 class="card-title">Appointments</h2>
                    <p class="card-sub">In this period, by status</p>
                  </div>
                  <span v-if="statusRows.length" class="score-pill">{{ statusTotal }} total</span>
                </div>
                <template v-if="statusRows.length">
                  <div class="flex items-center justify-center p-5 pb-2">
                    <div class="h-[190px] w-[190px]"><Doughnut :data="statusChart" :options="doughnutOptions" :plugins="[centerText]" /></div>
                  </div>
                  <ul class="space-y-2.5 p-5 pt-3">
                    <li v-for="[s, n] in statusRows" :key="s" class="flex items-center gap-3">
                      <span class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ background: statusColor(s) }"></span>
                      <span class="w-24 shrink-0 text-sm font-medium text-[#33353A]">{{ s }}</span>
                      <div class="h-2 flex-1 overflow-hidden rounded-full bg-[#F4F5F7]"><div class="h-full rounded-full transition-[width] duration-500" :style="{ width: statusBar(n), background: statusColor(s) }"></div></div>
                      <span class="w-8 text-right text-sm font-semibold tabular-nums">{{ n }}</span>
                    </li>
                  </ul>
                </template>
                <div v-else class="px-5 py-12 text-center">
                  <CalendarDays class="mx-auto text-[#B9BBC1]" :size="25" />
                  <p class="mt-3 text-sm font-medium text-[#555860]">None in this period</p>
                </div>
              </section>
            </div>
          </div>

          <!-- ============ C. Activity ============ -->
          <div class="sec-label !mb-0">C. Activity and outcomes</div>
          <div class="grid min-w-0 gap-5 md:grid-cols-2 xl:grid-cols-3">

            <!-- Sessions by mode -->
            <section class="card flex h-[360px] flex-col overflow-hidden">
              <div class="card-head shrink-0">
                <div>
                  <h2 class="card-title">Sessions completed</h2>
                  <p class="card-sub">By mode of contact</p>
                </div>
                <span class="score-pill">{{ totalSessions }} total</span>
              </div>
              <ul v-if="modes.length" class="min-h-0 flex-1 space-y-5 overflow-y-auto p-5">
                <li v-for="[mode, n] in modes" :key="mode">
                  <div class="flex items-baseline justify-between gap-3 text-sm">
                    <span class="font-medium text-[#33353A]">{{ mode }}</span>
                    <span class="tabular-nums"><span class="font-semibold">{{ n }}</span><span class="ml-2 text-[13px] text-[#858891]">{{ share(n) }}</span></span>
                  </div>
                  <div class="mt-2 h-2 overflow-hidden rounded-full bg-[#F4F5F7]"><div class="h-full rounded-full bg-[#C8102E] transition-[width] duration-500" :style="{ width: bar(n) }"></div></div>
                </li>
              </ul>
              <div v-else class="flex flex-1 flex-col items-center justify-center px-5 text-center">
                <ClipboardCheck class="mx-auto text-[#B9BBC1]" :size="25" />
                <p class="mt-3 text-sm font-medium text-[#555860]">No sessions completed in this period</p>
              </div>
            </section>

            <!-- Referral analytics -->
            <section class="card flex h-[360px] flex-col overflow-hidden">
              <div class="card-head shrink-0">
                <div>
                  <h2 class="card-title">Referral analytics</h2>
                  <p class="card-sub">Recorded referrals by type</p>
                </div>
                <span class="score-pill">{{ referralTotal }} total</span>
              </div>
              <ul v-if="referralRows.length" class="min-h-0 flex-1 divide-y divide-[#F0F1F3] overflow-y-auto">
                <li v-for="[type, count] in referralRows" :key="type" class="flex items-center gap-3 px-5 py-3.5 transition hover:bg-[#FCFCFD]">
                  <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#FCE8EB] text-[#B30F2A]"><Share2 :size="16" /></span>
                  <div class="min-w-0 flex-1">
                    <p class="truncate text-sm font-medium text-[#33353A]">{{ type }}</p>
                    <p class="text-xs text-[#858891]">{{ referralShare(count) }} of referrals</p>
                  </div>
                  <span class="text-[17px] font-semibold tabular-nums text-[#A10E24]">{{ count }}</span>
                </li>
              </ul>
              <div v-else class="flex flex-1 flex-col items-center justify-center px-5 text-center">
                <Share2 class="mx-auto text-[#B9BBC1]" :size="25" />
                <p class="mt-3 text-sm font-medium text-[#555860]">No referrals recorded in this period</p>
              </div>
            </section>

            <!-- Baseline surveys -->
            <section class="card flex h-[360px] flex-col overflow-hidden md:col-span-2 xl:col-span-1">
              <div class="card-head shrink-0">
                <div>
                  <h2 class="card-title">Baseline surveys</h2>
                  <p class="card-sub">Aggregate completion and declination only</p>
                </div>
                <span class="score-pill">{{ baselineTotal }} total</span>
              </div>
              <ul class="min-h-0 flex-1 space-y-3 overflow-y-auto p-5">
                <li v-for="[s, n] in baselineRows" :key="s" class="rounded-xl border border-[#ECEDEF] bg-[#FAFAFB] p-4">
                  <div class="flex items-baseline justify-between gap-3">
                    <span class="text-sm font-medium text-[#737780]">{{ s }}</span>
                    <span class="text-2xl font-semibold tabular-nums" :class="baselineTone(s)">{{ n }}</span>
                  </div>
                  <div class="mt-3 h-2 overflow-hidden rounded-full bg-[#EEF0F3]">
                    <div class="h-full rounded-full transition-[width] duration-500" :style="{ width: baselineBar(n), background: baselineColor(s) }"></div>
                  </div>
                  <p class="mt-1.5 text-xs text-[#858891]">{{ baselineShare(n) }} of surveys</p>
                </li>
              </ul>
            </section>
          </div>
        </div>
      </template>

      <!-- ============ Shared programme appointment calendar ============ -->
      <section v-if="showCalendar && calendar.data" class="card mt-5 overflow-hidden">
        <div class="card-head">
          <div>
            <h2 class="card-title">{{ data?.scope === "WoC" ? "WoC appointment calendar" : "KRCTI counsellor calendar" }}</h2>
            <p class="card-sub">{{ filteredCalendar.length }} appointment{{ filteredCalendar.length === 1 ? "" : "s" }} in this period</p>
          </div>
          <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[#FCE8EB] text-[#B30F2A]"><CalendarDays :size="18" /></span>
        </div>
        <div class="no-print flex flex-wrap items-end justify-between gap-4 border-b border-[#ECEDEF] bg-[#FAFAFB] px-5 py-4 sm:px-6">
          <div class="min-w-0">
            <p class="text-sm font-semibold text-[#33353A]">Filter calendar</p>
            <p class="mt-0.5 text-xs text-[#858891]">Choose whose appointments to view</p>
          </div>
          <label for="calendar-counsellor" class="block w-full max-w-md text-xs font-semibold text-[#555860]">Counsellor
            <span class="relative mt-1.5 block">
            <select id="calendar-counsellor" v-model="selectedCounsellor" class="field calendar-select">
              <option value="">Select a counsellor</option>
              <option value="__all__">All counsellors</option>
              <option v-for="counsellor in counsellorOptions" :key="counsellor.name" :value="counsellor.name">{{ counsellor.full_name }}</option>
            </select>
            <ChevronDown :size="17" class="pointer-events-none absolute right-3.5 top-1/2 -translate-y-1/2 text-[#737780]" />
            </span>
          </label>
        </div>
        <div v-if="filteredCalendar.length" class="overflow-x-auto">
          <table class="w-full min-w-[720px] text-left text-sm">
            <thead>
              <tr class="bg-[#FAFAFB] text-[11px] font-semibold uppercase tracking-wide text-[#858891]">
                <th class="whitespace-nowrap px-5 py-3">When</th>
                <th class="whitespace-nowrap px-3 py-3">Counsellor</th>
                <th class="whitespace-nowrap px-3 py-3">Session</th>
                <th class="whitespace-nowrap px-3 py-3">Mode</th>
                <th class="whitespace-nowrap px-3 py-3">Status</th>
                <th class="whitespace-nowrap px-5 py-3">Client record</th>
              </tr>
            </thead>
            <tbody v-for="group in calendarGroups" :key="group.scholar_code">
              <tr class="border-t border-[#ECEDEF] bg-[#FAFAFB]">
                <th colspan="6" class="px-5 py-2.5 text-left text-[13px] font-semibold text-[#2B2F36]">
                  Scholar/Participant Code
                  <span class="ml-1.5 rounded-md bg-[#FCE8EB] px-2 py-0.5 text-[#A10E24]">{{ group.scholar_code }}</span>
                  <span class="ml-2 text-xs font-normal text-[#858891]">{{ group.appointments.length }} appointment{{ group.appointments.length === 1 ? '' : 's' }}</span>
                </th>
              </tr>
              <tr v-for="(r, i) in group.appointments" :key="`${group.scholar_code}-${i}`" class="border-t border-[#F0F1F3] transition hover:bg-[#FCFCFD]">
                <td class="whitespace-nowrap px-5 py-3.5 font-medium tabular-nums text-[#33353A]">{{ fmtDateTime(r.start) }}</td>
                <td class="whitespace-nowrap px-3 py-3.5 text-[#555860]">{{ r.counsellor }}</td>
                <td class="whitespace-nowrap px-3 py-3.5 text-[#555860]">{{ r.session_type }}</td>
                <td class="whitespace-nowrap px-3 py-3.5 text-[#555860]">{{ r.mode }}</td>
                <td class="px-3 py-3.5"><Badge :label="r.overdue ? 'Overdue' : r.status" :theme="r.overdue ? 'red' : statusTheme(r.status)" /></td>
                <td class="px-5 py-3.5"><router-link :to="{ name: 'ProgrammeClientDetail', params: { name: r.client_id } }" class="font-semibold text-[#B30F2A] hover:underline">View record</router-link></td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="px-5 py-12 text-center">
          <CalendarDays class="mx-auto text-[#B9BBC1]" :size="25" />
          <p class="mt-3 text-sm font-medium text-[#555860]">{{ selectedCounsellor ? "No appointments for this counsellor in the selected period." : "Select a counsellor to view appointments, or choose All counsellors." }}</p>
        </div>
      </section>
    </div>
  </main>
</template>

<script setup>
import { createResource } from "frappe-ui"
import { computed, nextTick, onMounted, ref, watch } from "vue"
import { useRoute } from "vue-router"
import { Archive, ArrowUpRight, CalendarDays, ChevronDown, ClipboardCheck, Clock, LockKeyhole, Share2, Users } from "lucide-vue-next"
import { Chart as ChartJS, ArcElement, BarElement, CategoryScale, LinearScale, Tooltip } from "chart.js"
import { Bar, Doughnut } from "vue-chartjs"
import { fmtDateTime } from "../data/format"
import { me } from "../data/me"

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip)
ChartJS.defaults.font.family = "Inter, system-ui, sans-serif"
ChartJS.defaults.color = "#8A909A"

// Fixed reporting window (no user-facing date controls)
const iso = (d) => new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10)
const daysAgo = (n) => iso(new Date(Date.now() - n * 86400000))
const to = iso(new Date())
const from = daysAgo(30)
const todayLabel = new Date().toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long", year: "numeric" })

const route = useRoute()
const summary = createResource({ url: "krcti_mhpss.api.oversight.programme_summary" })
const calendar = createResource({ url: "krcti_mhpss.api.oversight.programme_calendar" })
const counsellors = createResource({ url: "krcti_mhpss.api.oversight.programme_counsellors" })
const selectedCounsellor = ref("")
const focusCounsellors = ref(false)
const counsellorSection = ref(null)
const syncedAt = ref("")
const data = computed(() => summary.data)
const showCalendar = computed(() => ["krcti_pm", "woc_pm", "admin"].includes(me.data?.role))

let focusTimer
function highlightCounsellors() {
	focusCounsellors.value = true
	nextTick(() => counsellorSection.value?.scrollIntoView({ behavior: "smooth", block: "center" }))
	clearTimeout(focusTimer)
	focusTimer = setTimeout(() => (focusCounsellors.value = false), 3000)
}

function load() {
	summary.submit({ date_from: from, date_to: to })
	if (showCalendar.value) {
		calendar.submit({ date_from: from, date_to: to })
		if (!counsellors.data) counsellors.submit()
	}
}
onMounted(() => (me.data ? load() : me.reload()))
watch(() => me.data, load)
watch([() => route.query.focus, data], ([focus, currentData]) => {
	if (focus === "counsellors" && currentData?.by_counsellor) highlightCounsellors()
}, { immediate: true })
watch(() => summary.data, (v) => {
	if (v) syncedAt.value = new Date().toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" })
})

// Figures
const sum = (o) => Object.values(o || {}).reduce((a, b) => a + b, 0)
const totalSessions = computed(() => data.value?.completed_sessions ?? sum(data.value?.sessions_by_mode))
const dashboardSessionGroups = computed(() => [
	{ title: "Sessions by scholar gender", rows: data.value?.sessions_by_gender || {}, color: "#C8102E" },
	{ title: "Sessions per college", rows: data.value?.sessions_by_institution || {}, color: "#2F6F8F" },
	{ title: "Session mode", rows: data.value?.sessions_by_contact_mode || {}, percent: true, color: "#C9A227" },
])
const sessionPct = (count) => (data.value?.cumulative_sessions ? Math.round((count / data.value.cumulative_sessions) * 100) : 0)
// Bar rows for a breakdown card: width is the share of the cumulative total for the percent group, otherwise relative to the largest row
const groupRows = (group) => {
	const entries = Object.entries(group.rows || {}).sort((a, b) => b[1] - a[1])
	const max = Math.max(1, ...entries.map(([, n]) => n))
	return entries.map(([label, n]) => ({ label, n, pct: sessionPct(n), width: group.percent ? sessionPct(n) : Math.round((n / max) * 100) }))
}

const observationLabels = {
	followup_evident_changes_present: "Any evident changes?",
	followup_mood_affect: "Mood and affect",
	followup_wellbeing_rating: "Current emotional and psychological wellbeing",
}
const observationSummaries = computed(() => Object.entries(data.value?.counsellor_observations || {}).map(([field, summary]) => ({ field, label: observationLabels[field] || field, responses: summary.responses || 0, percentages: summary.percentages || {} })))
const OBS_PALETTE = ["#C8102E", "#2F6F8F", "#C9A227", "#6B6A66", "#146C3A", "#7A3FB5"]
const OBS_NAMED = { Yes: "#2F6F8F", No: "#C8102E", Low: "#2F6F8F", Medium: "#C9A227", Moderate: "#C9A227", High: "#C8102E" }
const obsSegments = (item) => Object.entries(item.percentages || {}).map(([answer, percent], i) => ({ answer, percent, color: OBS_NAMED[answer] || OBS_PALETTE[i % OBS_PALETTE.length] }))

// Sessions per month (short month names when the key is YYYY-MM)
const monthLabel = (key) => (/^\d{4}-\d{2}$/.test(key) ? new Date(`${key}-01T00:00:00`).toLocaleDateString(undefined, { month: "short" }) : key)
const monthRows = computed(() => {
	let entries = Object.entries(data.value?.sessions_by_month || {})
	if (entries.length && entries.every(([key]) => /^\d{4}-\d{2}$/.test(key))) entries = entries.sort(([a], [b]) => a.localeCompare(b))
	return entries.map(([key, count]) => ({ key, count, label: monthLabel(key) }))
})
const maxMonth = computed(() => Math.max(1, ...monthRows.value.map((row) => row.count)))

const modes = computed(() => Object.entries(data.value?.sessions_by_mode || {}).sort((a, b) => b[1] - a[1]))
const mostSessions = computed(() => Math.max(1, ...modes.value.map(([, n]) => n)))
const bar = (n) => `${Math.round((n / mostSessions.value) * 100)}%`
const share = (n) => (totalSessions.value ? `${Math.round((n / totalSessions.value) * 100)}%` : "0%")
const statusRows = computed(() => Object.entries(data.value?.appointments_by_status || {}))
const statusTotal = computed(() => statusRows.value.reduce((a, [, n]) => a + n, 0))
const statusBar = (n) => `${statusTotal.value ? Math.round((n / statusTotal.value) * 100) : 0}%`

// Baseline surveys
const baselineRows = computed(() => ["Completed", "Declined", "Pending"].map((s) => [s, data.value?.baseline?.[s] || 0]))
const baselineTotal = computed(() => baselineRows.value.reduce((a, [, n]) => a + n, 0))
const baselineTone = (s) => ({ Completed: "text-[#146C3A]", Declined: "text-[#A10E24]", Pending: "text-[#8A4B00]" })[s] || ""
const BASELINE_COLORS = { Completed: "#1F9D55", Declined: "#C8102E", Pending: "#E8A317" }
const baselineColor = (s) => BASELINE_COLORS[s] || "#8A909A"
const baselineBar = (n) => `${baselineTotal.value ? Math.round((n / baselineTotal.value) * 100) : 0}%`
const baselineShare = (n) => baselineBar(n)

const referralRows = computed(() => Object.entries(data.value?.referrals || {}))
const referralTotal = computed(() => referralRows.value.reduce((a, [, n]) => a + n, 0))
const referralShare = (n) => (referralTotal.value ? `${Math.round((n / referralTotal.value) * 100)}%` : "0%")
const trendRows = computed(() => data.value?.appointment_trends || [])
const trendTotal = computed(() => trendRows.value.reduce((a, r) => a + r.total, 0))
const counsellorOptions = computed(() => [...(counsellors.data || [])].sort((a, b) => a.full_name.localeCompare(b.full_name)))
watch(counsellorOptions, (options) => {
	if (selectedCounsellor.value && selectedCounsellor.value !== "__all__" && !options.some((person) => person.name === selectedCounsellor.value)) selectedCounsellor.value = ""
})
const filteredCalendar = computed(() => {
	if (!selectedCounsellor.value) return []
	if (selectedCounsellor.value === "__all__") return calendar.data || []
	return (calendar.data || []).filter((appointment) => appointment.counsellor_id === selectedCounsellor.value)
})
const calendarGroups = computed(() => {
	const groups = new Map()
	for (const appointment of filteredCalendar.value) {
		const scholar_code = appointment.scholar_code || "Code unavailable"
		if (!groups.has(scholar_code)) groups.set(scholar_code, [])
		groups.get(scholar_code).push(appointment)
	}
	return [...groups.entries()]
		.sort(([a], [b]) => a.localeCompare(b, undefined, { numeric: true }))
		.map(([scholar_code, appointments]) => ({ scholar_code, appointments }))
})
const formatDay = (day) => new Date(`${day}T00:00:00`).toLocaleDateString(undefined, { month: "short", day: "numeric" })

const statusTheme = (s) => ({ Completed: "green", Cancelled: "gray", Scheduled: "blue", Overdue: "red" })[s] || "gray"
const STATUS_COLORS = { Completed: "#1F9D55", Cancelled: "#B4B9C2", Scheduled: "#2F6FED", Overdue: "#C8102E" }
const statusColor = (s) => STATUS_COLORS[s] || "#8A909A"
const initials = (name) => (name || "?").split(/\s+/).filter(Boolean).slice(0, 2).map((p) => p[0]).join("").toUpperCase()

// Counsellor delivery rate
const delivery = (r) => {
	const total = (r.completed_in_range || 0) + (r.upcoming || 0) + (r.overdue || 0)
	return total ? Math.round(((r.completed_in_range || 0) / total) * 100) : 0
}
const deliveryColor = (r) => (r.overdue && delivery(r) < 50 ? "bg-[#C8102E]" : delivery(r) >= 70 ? "bg-[#1F9D55]" : "bg-[#E8A317]")

const tiles = computed(() => {
	const c = data.value?.caseload || {}
	return [
		{ label: "Active clients", value: (c.Active ?? 0) + (c["Follow-Up Pending"] ?? 0), hint: "View active clients", icon: Users, tile: "bg-[#FCE8EB] text-[#B30F2A]", to: { name: "ProgrammeClients", query: { status: "Active" } } },
		{ label: "Pending follow-ups", value: data.value?.pending_followups ?? c["Follow-Up Pending"] ?? 0, hint: "See counsellor workload", icon: Clock, tile: "bg-[#FFF4D9] text-[#A87814]", to: { name: "Programme", query: { focus: "counsellors" } } },
		{ label: "Closed cases", value: c.Closed ?? 0, hint: "View closed clients", icon: Archive, tile: "bg-[#E4E6EA] text-[#3A3F47]", to: { name: "ProgrammeClients", query: { status: "Closed" } } },
		{ label: "Sessions completed", value: totalSessions.value, hint: "View all sessions", icon: ClipboardCheck, tile: "bg-[#EAF5EE] text-[#26834B]", to: { name: "ProgrammeSessions" } },
	]
})

// ---- Charts ----
const trendChart = computed(() => {
	const max = Math.max(1, ...trendRows.value.map((r) => r.total))
	return {
		labels: trendRows.value.map((r) => formatDay(r.date)),
		datasets: [{
			data: trendRows.value.map((r) => r.total),
			backgroundColor: trendRows.value.map((r) => (r.total === max ? "#C8102E" : "#F3B8C1")),
			hoverBackgroundColor: "#A10E24",
			borderRadius: 8,
			borderSkipped: false,
			maxBarThickness: 36,
		}],
	}
})
const trendOptions = {
	responsive: true,
	maintainAspectRatio: false,
	plugins: {
		legend: { display: false },
		tooltip: { backgroundColor: "#2B2F36", padding: 10, cornerRadius: 8, displayColors: false, callbacks: { label: (c) => `${c.parsed.y} appointment${c.parsed.y === 1 ? "" : "s"}` } },
	},
	scales: {
		x: { grid: { display: false }, border: { display: false }, ticks: { maxRotation: 0, autoSkip: true, maxTicksLimit: 8, font: { size: 11 } } },
		y: { beginAtZero: true, border: { display: false }, grid: { color: "#EEF0F3" }, ticks: { precision: 0, font: { size: 11 } } },
	},
}

const statusChart = computed(() => ({
	labels: statusRows.value.map(([s]) => s),
	datasets: [{
		data: statusRows.value.map(([, n]) => n),
		backgroundColor: statusRows.value.map(([s]) => statusColor(s)),
		borderColor: "#fff",
		borderWidth: 3,
		hoverOffset: 4,
	}],
}))
const doughnutOptions = {
	responsive: true,
	maintainAspectRatio: false,
	cutout: "72%",
	plugins: { legend: { display: false }, tooltip: { backgroundColor: "#2B2F36", padding: 10, cornerRadius: 8 } },
}
const centerText = {
	id: "centerText",
	afterDraw(chart) {
		const { ctx, chartArea: { left, right, top, bottom } } = chart
		const x = (left + right) / 2
		const y = (top + bottom) / 2
		ctx.save()
		ctx.textAlign = "center"
		ctx.textBaseline = "middle"
		ctx.fillStyle = "#2B2F36"
		ctx.font = "600 30px Inter, system-ui, sans-serif"
		ctx.fillText(String(statusTotal.value), x, y - 8)
		ctx.fillStyle = "#8A909A"
		ctx.font = "12px Inter, system-ui, sans-serif"
		ctx.fillText("appointments", x, y + 16)
		ctx.restore()
	},
}

</script>

<style scoped>
/* ---------- Surfaces ---------- */
.card {
	border-radius: 12px;
	border: 1px solid #e4e6ea;
	background: #fff;
	box-shadow: 0 1px 2px rgba(20, 25, 35, 0.03);
	transition: border-color 0.2s, box-shadow 0.2s;
}
.card:hover { border-color: #d9dbe0; box-shadow: 0 4px 14px -6px rgba(20, 25, 35, 0.12); }
.card-head {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 12px;
	padding: 16px 20px;
	border-bottom: 1px solid #ecedef;
}
.card-title { font-size: 16px; font-weight: 600; line-height: 24px; color: #25272b; }
.card-sub { margin-top: 2px; font-size: 12px; color: #858891; }
.sec-label { margin: 28px 0 10px; color: #737780; font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; }
.mini-label { color: #737780; font-size: 11px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; }

/* ---------- Controls ---------- */
.field {
	display: block;
	height: 48px;
	width: 100%;
	border-radius: 11px;
	border: 1px solid #d9dbe0;
	background: #fff;
	padding: 0 42px 0 14px;
	font: 500 14px Inter, system-ui, sans-serif;
	color: #2b2f36;
	box-shadow: 0 1px 2px rgba(20, 25, 35, 0.04);
	cursor: pointer;
}
.calendar-select { appearance: none; -webkit-appearance: none; transition: border-color 0.15s, box-shadow 0.15s; }
.calendar-select:hover { border-color: #bfc2c8; }
.field:focus { outline: none; border-color: #c8102e; box-shadow: 0 0 0 3px rgba(200, 16, 46, 0.12); }
.score-pill {
	border-radius: 8px;
	background: #fce8eb;
	padding: 5px 10px;
	font-size: 12.5px;
	font-weight: 600;
	color: #a10e24;
	font-variant-numeric: tabular-nums;
	white-space: nowrap;
}

/* ---------- Charts and bars ---------- */
.col-grid { background-image: linear-gradient(to top, #f0f1f3 1px, transparent 1px); background-size: 100% 25%; }
.col-bar { height: var(--h); animation: grow-y 0.8s cubic-bezier(0.22, 1, 0.36, 1) both; }
.bar-fill { width: var(--w); animation: grow-x 0.8s cubic-bezier(0.22, 1, 0.36, 1) both; }
.stack-seg { animation: fade-in 0.7s ease both; transition: filter 0.15s; }
.stack-seg:hover { filter: brightness(1.1); }
@keyframes grow-x { from { width: 0; } to { width: var(--w); } }
@keyframes grow-y { from { height: 0; } to { height: var(--h); } }
@keyframes fade-in { from { opacity: 0; } to { opacity: 1; } }
@media (prefers-reduced-motion: reduce) {
	.col-bar, .bar-fill, .stack-seg { animation: none; }
}

/* ---------- Print ---------- */
@media print {
	.no-print, button, .field { display: none !important; }
	main { min-height: 0 !important; background: white !important; padding: 0 !important; }
	main > div { max-width: none !important; }
	.card { break-inside: avoid; box-shadow: none !important; }
	.col-bar, .bar-fill, .stack-seg { animation: none; }
	/* Let the counsellor card flow naturally when printing instead of being absolutely sized */
	#counsellor-performance { position: static !important; max-height: none !important; }
	#counsellor-performance > div { overflow: visible !important; }
}
</style>
