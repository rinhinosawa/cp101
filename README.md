# Equity Analysis of Employment Accessibility Reductions Resulting From Measure RTM 2027 BART Service Cuts

CP101 Group Project - #5 Transit Fiscal Cliff
Chloe Chon, Eliot Cummings, Rin Hinosawa, & Asha Genett

## Executive Summary and Motivations

BART is experiencing a fiscal cliff. Bay Area residents recently voted on Measure RTM, a tax measure to fund regional transportation operations and administration. Although the measure passed, the 2027 Alternative Service Plan would have resulted in station closures and line headways cut to once every 30 minutes on the Blue, Yellow, and Orange lines. Riders across Alameda, Contra Costa, San Francisco, San Mateo, and Santa Clara counties would've faced longer waits and the people who depend the most on BART would feel the cuts first.

BART is widely utilized as a commuter service, providing critical access to job opportunities across the Bay Area. The longer waits and closed stations could decrease the number of jobs riders could reach, potentially spreading those losses unevenly. We aim to understand how job accessibility changes with the proposed cuts, with a focus on equity for historically marginalized or disadvantaged communities. This GitHub page walks through our data, workflow, analysis, and results.

**Research question:** How will BART's planned 2027 frequency reductions, 30-minute headways on the Yellow, Blue, and Orange lines affect employment accessibility for Bay Area residents? Are the resulting employment accessibility losses disproportionately concentrated in lower-income, Black, or Hispanic communities? 

**Scale:** To analyze this question, we narrowed our scope to residents within a half-mile walk or 15-minute drive of a BART station in the five BART counties. We aggregated to census block groups, so our results describe catchment areas and not individual observations. Separating catchment areas differently or using tract level data instead of block groups, would change how stations are affected (this Modifiable Areal Unit Problem is elaborated on in our limitations). Census block groups were selected because they provide sufficient spatial resolution while maintaining access to socioeconomic and demographic data. Using census tracts would obscure localized differences in accessibility, while using census blocks would limit the availability of ACS demographic variables. Block groups therefore provide a balance between geographic precision and data availability.

## Data

| Source | Used for |
|---|---|
| LEHD LODES 2023 Workplace and Origin-destination (WAC and OD) | Jobs by workplace tract and block group, low-wage jobs (earnings under $1,250 a month), home to work commute links separated by block group |
| Census TIGER/Line 2023 | Tract and block group boundaries for Alameda, Contra Costa, San Francisco, San Mateo, and Santa Clara counties |
| American Community Survey | Block group population, race and ethnicity, median household income |
| BART GTFS and station locations | Station points, train times, headways |
| OpenStreetMap | Walking and driving networks around each station |

## Missing Data and Dark Data Types

**Data we know are missing:** Suppressed ACS incomes (above), Millbrae (20 accessible jobs before the cut and no routable result after it), and 12 stations with no accessible jobs before or after at any walking cutoff. We left Millbrae out of totals rather than counting it as zero loss, because leaving it in would understate the cuts.

**Data we don't know are missing:** LODES leaves out self-employed and informal workers, who may be more common in lower-income areas and has been complicated by contracted remote work after COVID-19. This missing data would understate the number of jobs at stake for those workers.

**Choosing just some cases:** We include only block groups whose centroid snaps within 500 m of a reachable street node. Only 37 of 49 stations have any block group within a half-mile walk. The 12 without are mostly suburban end-of-line stations (ie Antioch, Pittsburg/Bay Point, Fremont and Walnut Creek), so our walking results say nothing about riders there.

**Missing what matters:** Although ACS data provides neighborhood-level vehicle ownership statistics, we lack individual-level information on BART riders' vehicle ownership, commuting behavior, ridership, and remote work arrangements. These limitations prevent us from determining how dependent individual commuters are on BART and whether they have alternative transportation options.

**Data which might have been:** We model a service cut that has not happened, so there is no observed outcome to check against.

**Changes with time:** Jobs and incomes are from 2023 and the scenario is for 2027.

**Definitions of data:** "Accessible" is a yes-or-no test at a fixed cutoff, so a 44-minute trip counts the same as a 10-minute one.

**Measurement error and obscured data:** ACS estimates have margins of error, and LODES adds noise to protect privacy. Its OD file is partly built from synthetic data.

**Extrapolating beyond your data:** Our results apply to commute links in these five counties, in the 2023 baseline, and should not be extended to other trips or other years.

Of the 49 stations considered in the catchment analysis, 12 (24.5%) had no qualifying block groups within the walking catchment. These exclusions disproportionately affect suburban station areas, limiting the geographic representativeness of the walking analysis. Increasing the walking distance threshold could capture additional communities, but would introduce assumptions about commuters' willingness to walk longer distances. Consequently, the walking results should be interpreted as conditional on our selected catchment definition rather than representative of all BART riders.

## Method

**Pipeline:** Raw data is downloaded using `analysis/data_download.py` and cleaned using `analysis/pipeline.py`. The notebook `notebooks/data_exploration_processing_2.ipynb` constructs station catchments and performs transportation routing, while `notebooks/visualizations.ipynb` generates the visualizations. Reproduction instructions are provided in `REPRODUCE.md`.

| Step | Records Before | Records After | Reasoning |
|---|---|---|---|
| Keep BART parent stations only | 287 | 50 | Platform rows would count each station more than once |
| Keep tracts in the five counties | 9,129 | 1,447 | Only BART counties are in the study area |
| Drop tracts with no land | 1,447 | 1,442 | Water-only tracts have no residents or jobs |
| Keep LODES blocks in the five counties | 262,357 | 39,265 | LODES covers all of California |
| Add LODES blocks up to tracts | 39,265 | 1,441 | We join jobs to tracts |
| Keep block groups in the five counties | 25,607 | 4,196 | Same study area |
| Drop block groups with no land | 4,196 | 4,191 | Water-only block groups have no jobs |
After the block group steps, we keep only LODES commute pairs (OD) with both home and workplace in the study block groups, and drop pairs within a single block group or station, because those trips do not use BART. These filters are in `notebooks/data_exploration_processing_final.ipynb`.

**Projection:** All distance work uses EPSG:26910, NAD83 / UTM Zone 10N. It is measured in meters and covers the whole Bay Area in one zone with little distortion, so snapping distances and areas are accurate. We did not use a state-wide equal-area projection (EPSG:3310) because we need accurate distances more than areas.

**Spatial joins:** Two spatial operations carry the final results.
Block groups to station catchments: We snap each block group's population-weighted centroid to the nearest street node (at most 500 m away) and keep it if that node is reachable from a station: within half a mile on the walking network, or within 15 minutes on the driving network. Of 4,191 block groups, 191 were assigned to 37 walk catchments and 786 to 49 drive catchments. Each block group goes to its nearest station by network cost, so it is never counted twice. We chose network distance over a simple buffer because a circle ignores rivers, freeways and hills. Stations to tracts (gpd.sjoin, inner join, predicate within, in pipeline.py): all 50 stations matched exactly one tract, which gives each station its county.

**Accessibility:** We use r5py with BART GTFS to compute station-to-station travel times for a Tuesday morning departure window (7:30 to 8:30 am, with at most 5 minutes of walking at each end). A commute link is the number of workers (LODES OD, all jobs, 2023) living in one block group and working in another. A link is accessible when the home block group's station and the workplace block group's station are connected within the cutoff. Workplaces are always assigned through the walk catchment. We compute this for the baseline timetable and again after the cut, at cutoffs of 30, 45 and 60 minutes. The 45-minute threshold was selected as an intermediate measure of employment accessibility between the more restrictive 30-minute threshold and the more inclusive 60-minute threshold. Rather than relying on a single cutoff, we evaluated all three thresholds to determine whether our findings were sensitive to the definition of accessibility. An alternative approach would be a distance-decay model that assigns progressively lower weights to jobs as travel time increases. However, fixed thresholds were selected because they provide a more straightforward comparison of accessibility before and after service reductions.We use 45 minutes as the main result and the other two as a sensitivity check.

The accessibility metric represents the number of existing employment connections that can be reached within the specified modeled travel-time threshold. It does not represent the number of unique job vacancies, observed BART passengers, or actual employment losses. Consequently, the results describe potential reductions in transportation access to employment rather than reductions in employment itself.

**Modeling the cut:** BART's GTFS lists each departure separately, so we could not simply edit a headway, and instead we raised the expected wait to match a train every 30 minutes on the three lines and removed the Red and Green lines from routing. The alternative, rewriting the timetable itself, was not feasible with this data. As a second scenario, we also model BART's Phase 1 closures of the lowest-ridership stations (Castro Valley, North Concord/Martinez, Orinda, Pittsburg Center, San Bruno, South Hayward, South San Francisco, Warm Springs/South Fremont, West Dublin/Pleasanton, and OAK, which is not in our station geometry). Closed stations are removed from routing, and their block groups are reassigned to the nearest open station. Both scenarios use the same baseline commutes, so the results are directly comparable.

**Validation:** The code asserts that each block group has a single assigned station and that joins are many-to-one. We checked that results move in the expected direction as the cutoff changes. 

**Alternatives we did not use:** Tracts would be coarser and would blur catchment edges, and census blocks are finer but have no ACS data. We report totals and shares rather than means of station values, using the Pearson correlation as a descriptive check, not as a model. The demographics map uses equal-interval classes (eight classes spanning each variable's observed range), so a given color step means the same percentage-point difference everywhere on the map. Equal intervals can put most block groups in the lowest classes when a variable is skewed, as the shares of Black and Hispanic residents are. Quantile classes would spread them out, but would give different step sizes in different parts of the legend. Our model assumes that employment locations remain constant between scenarios, passengers arrive randomly at BART stations, and commuters access the station assigned to their census block group. Holding employment and population distributions constant allows us to isolate modeled accessibility changes associated with service reductions. However, commuters may respond by adjusting their departure times, selecting alternative stations, or switching transportation modes. The results therefore represent modeled changes in employment accessibility rather than predictions of actual employment or ridership losses. 

Pearson correlation was selected to measure the strength and direction of linear relationships between station catchment demographics and employment accessibility losses. An alternative would be Spearman rank correlation, which can capture monotonic relationships and is less sensitive to extreme observations. However, Pearson correlation provides a straightforward descriptive measure. Its limitations include sensitivity to outliers, nonlinear relationships, and spatial dependence between neighboring station catchments.

## Visualization 1: BART Catchments 

<iframe src="visualizations/maps/bart_catchments_demographics.html" width="100%" height="650" style="border: 1px solid #ddd; border-radius: 8px;" title="BART station catchments and block group demographics"></iframe>

The walk catchments hold 230,966 residents and the drive catchments 1,079,658. Most of the area shown is in Alameda and Contra Costa counties. In the top right corner, click between walking and driving to the BART station, as well as between demographic variables. Click on a block group to further inspect it, then click out to return to the larger map.

### Regional Employment Flow Patterns
<iframe src="visualizations/maps/bart_job_flows.html" width="100%" height="650" style="border: 1px solid #ddd; border-radius: 8px;" title="Home-to-work commute flows between block groups"></iframe>

Regional employment flows are concentrated around downtown San Francisco and downtown Oakland. Even stations located near the edges of the BART network, such as Berryessa, Antioch, Dublin/Pleasanton, and Millbrae, have substantial employment flows associated with San Francisco.

The central East Bay exhibits a different pattern, with stronger employment connections to downtown Oakland. Reverse commute flows generally reinforce these geographic patterns.

These findings highlight BART's potential importance in connecting residential communities to regional employment centers. However, the LODES data represent employment connections rather than observed BART trips. Further research incorporating commuter transportation modes would help determine how many of these workers depend on BART.

## Visualization 2: 45-Minute Employment Accessibility by BART Station

<iframe src="visualizations/maps/station_job_access_by_cutoff.html" width="100%" height="650" style="border: 1px solid #ddd; border-radius: 8px;" title="45-Minute Station Job Accessibility Map"></iframe>

Accessible jobs before and after the cuts, for stations with a before-and-after result (36 walking, 48 driving; 46 driving at 30 minutes). In the top right corner, click between walking and driving to the BART station, as well as inspect the three time cut-offs (30 min, 45 min, and 60 min).

Employment accessibility losses are generally lowest near major regional employment centers, particularly downtown San Francisco and downtown Oakland. The geographic distribution of accessibility losses changes considerably depending on the selected travel-time threshold.

At the 30-minute threshold, substantial losses are observed along the Peninsula. At 45 minutes, the areas surrounding Berkeley, Lafayette, San Leandro, and Castro Valley experience considerable losses. At 60 minutes, the highest losses shift toward Richmond, Pittsburg, Fremont, and the Tri-Valley region.

This spatial pattern suggests that distance from major employment centers may partially explain the distribution of accessibility losses. However, distance alone does not account for differences in service frequency, transfer requirements, and network connectivity. Further analysis could examine the relative importance of these factors.

## Walk and Drive Cut-offs By Time

**Figure 1:** Accessible jobs before and after the cuts, for stations with a before-and-after result (36 walking, 48 driving; 46 driving at 30 minutes).

| Mode | Cutoff | Jobs before | Jobs after | Lost | Share lost |
|---|---|---|---|---|---|
| Walk | 30 min | 22,797 | 19,335 | 3,462 | 15.2% |
| Walk | 45 min | 25,752 | 22,848 | 2,904 | 11.3% |
| Walk | 60 min | 26,637 | 25,008 | 1,629 | 6.1% |
| Drive | 30 min | 71,415 | 56,090 | 15,325 | 21.5% |
| Drive | 45 min | 86,181 | 73,316 | 12,865 | 14.9% |
| Drive | 60 min | 92,638 | 84,015 | 8,623 | 9.3% |

At 45 minutes, riders who walk to BART will lose 11.3% of accessible jobs and riders who drive will lose 14.9%, as shown in Figure 1 above. The loss is smaller at a 60-minute cutoff (6.1% and 9.3%) and larger at 30 minutes (15.2% and 21.5%). This is what we would expect if the longer wait pushes trips just over the line, where a longer cutoff leaves more slack to absorb it. These findings suggest that commuters with stricter travel-time constraints may be particularly vulnerable to frequency reductions. The larger proportional losses at shorter travel-time thresholds demonstrate how additional waiting time can substantially reduce the number of employment opportunities reachable within a fixed time budget. However, our analysis cannot determine whether commuters would accept longer journeys or whether their work schedules allow such flexibility. A follow-up question is whether workers with fixed shift schedules experience greater accessibility losses than workers with flexible schedules.

Several stations have no modeled accessible employment connections under the walking-access scenario. This may reflect surrounding land-use patterns, limited pedestrian connectivity, and the spatial distribution of residential populations. In particular, some population-weighted census block group centroids do not intersect the reachable pedestrian networks of these stations.

These results do not necessarily indicate that no residents can walk to these stations. Rather, they reflect limitations associated with our catchment definition and centroid-based spatial assignment methodology.

**Figure 2.** Number of employment connections no longer accessible within the 45-minute travel-time threshold following BART service reductions, by station and access mode. Source: 2023 LEHD LODES and BART GTFS.

![BART stations and # of jobs no longer reachable after 45 minutes, walking and driving](visualizations/chart_top_station_losses.png)

We also observe that the losses are concentrated in 10 of the 36 catchments and 15 of the 48 driving catchments (seen in both Figure 1 and Figure 2), which lose half or more of their accessible jobs, and the five largest losses make up 61% of the walking total and 50% of the driving total. The largest losses in jobs are at Ashby (539 walking, 50.3%), El Cerrito Plaza (416, 55.3%), North Berkeley (372, 53.2%) and Downtown Berkeley (281, 63.3%). Driving adds Pleasant Hill/Contra Costa Centre, San Leandro (1,019, 50.3%), Lafayette (75.5% of 734) and Castro Valley (69.4% of 1,346). By contrast, stations in downtown Oakland and MacArthur lose under 1% (Lake Merritt, 12th St and 19th St at 0.0% to 0.2% walking). 

## Job Accessibility and Income Levels

**Table 1.** Percentage of accessible employment connections lost at the 45-minute threshold, grouped into income quartiles based on the population-weighted average of census block group median household incomes within each station catchment.

| Income group | Walk: share lost | Drive: share lost |
|---|---|---|
| Lowest quarter | 9.2% | 5.6% |
| Second quarter | 23.7% | 27.1% |
| Third quarter | 6.3% | 18.9% |
| Highest quarter | 17.9% | 5.5% |

Following our null hypothesis, we find no clear link between a station's job loss and its catchment demographics based on our analysis. Across 36 walk and 48 drive catchments, the correlation between share lost and catchment income is not significant for driving or walking; The correlation between share lost and share of Black residents is -0.10 walking and -0.11 driving, and with share of Hispanic residents it is -0.17 walking and 0.03 driving. Table 1 shows that neither the lowest nor the highest income catchments lose the most, and instead we find that the second quarter loses the most. Based on this evidence we conclude that losses are not concentrated in low income communities. The absence of a clear linear relationship between catchment income and accessibility loss does not necessarily indicate an equitable distribution of impacts. Lower-income households may experience greater economic consequences from an equivalent reduction in employment accessibility because they may have fewer transportation alternatives. Furthermore, catchment-level demographic characteristics do not necessarily reflect the characteristics of actual BART commuters. Inferring individual-level impacts directly from these aggregate relationships would constitute an ecological fallacy. Additional rider-level data would be necessary to determine whether disadvantaged individuals are disproportionately affected.

**Figure 4.** Share of accessible jobs lost at the 45-minute cutoff against the median household income, poverty rate and share of zero-vehicle households of each station catchment, for walking (left) and driving (right). Each dot is a station catchment; the line is a population-weighted fit with a 95% confidence band. Sources: LEHD LODES 2023, ACS 2023 5-year estimates, BART GTFS. Our calculations.

![Scatter plots of percent of accessible jobs lost against catchment median income, poverty rate and zero-vehicle households, for walking and driving](visualizations/figures/job_loss_scatter_economic.png)

Figure 4 further shows the lack of significant correlation between median household income in catchment areas and share of reachable jobs lost after the service cuts, for both walking and driving. Though our analysis is thorough, with only a few dozen stations we also cannot rule out association between income level and losses from proposed BART service cuts. Because these are catchment-level figures, they say nothing about the people riding BART from any one block group. The income measure averages block-group medians weighted by population, which is not a true median, and leaves out the block groups with suppressed income.
In the bottom row, catchments with more zero-vehicle households lose less on average (about 1.8 percentage points less per 5 points of zero-vehicle share walking, and 2.9 driving), and the confidence bands for those slopes do not include zero.

The substantial variation in employment accessibility losses across station catchments makes consistent relationships with demographic characteristics difficult to identify. Some catchments lose nearly all modeled accessible employment connections, while others experience minimal losses. This variation suggests that transportation network characteristics and proximity to employment centers may help explain accessibility losses beyond demographic composition alone. Additionally, the limited size of station catchments and the relatively small number of station-level observations reduce our ability to identify statistically significant relationships.
Future research could investigate these relationships using a larger number of geographic observations and additional variables describing transportation availability and dependence.

A notable exception is the negative association between the proportion of zero-vehicle households and employment accessibility losses. This relationship may reflect the greater urban density and proximity to employment centers of neighborhoods with lower vehicle ownership.However, this association should not be interpreted causally. Households without vehicles may remain particularly vulnerable to service reductions because they have fewer transportation alternatives, even if their station catchments experience smaller modeled accessibility losses.

## Adding Station Closures

<iframe src="visualizations/maps/station_job_access_scenario1.html" width="100%" height="650" style="border: 1px solid #ddd; border-radius: 8px;" title="Station job access with Phase 1 closures"></iframe>

**Figure 5.** Accessible jobs within 45 minutes before and after the service cuts, with and without Phase 1 station closures. Closed stations are shown as unavailable. Source: LEHD LODES 2023, BART GTFS.

| Scenario | Mode | Jobs before | Jobs after | Share lost |
|---|---|---|---|---|
| Headway cuts only | Walk | 25,752 | 22,848 | 11.3% |
| Headway cuts + Phase 1 closures | Walk | 25,752 | 22,274 | 13.5% |
| Headway cuts only | Drive | 86,181 | 73,316 | 14.9% |
| Headway cuts + Phase 1 closures | Drive | 86,181 | 68,989 | 19.9% |

Adding the Phase 1 closures raises the share of accessible jobs lost from 11.3% to 13.5% for walking and from 14.9% to 19.9% for driving. Including station closures increases employment accessibility losses by an additional 2.2 percentage points for walking catchments and 5.0 percentage points for driving catchments relative to frequency reductions alone. This suggests that station closures introduce additional spatial barriers beyond increased waiting times. However, the model does not capture changes in parking demand, traffic congestion, or commuters' willingness to access alternative stations. Future analysis could investigate whether feeder bus services and improved connections to remaining stations would mitigate these additional losses.

## Limitations

### GTFS Data Limitations
While BART GTFS data provides accurate travel-time metrics between stations, it posed significant challenges for calculating travel-time metrics in our employment accessibility metric. Because BART's trip data codes each train departure independently through station arrival and departure times, there was no simple way to adjust line headways to model service cuts. To bypass this issue, we instead modeled headway changes by increasing the expected wait time for trains, only editing the GTFS data to remove the Red and Green lines from routing calculations.

### Behavioral Assumptions
We assume random arrival at BART stations, meaning that riders do not check timetables or plan their trips ahead of time to minimize wait time. In reality, many users would adjust their departure time in line with service reductions. Because we are studying employment access, however, many commuters have to arrive at their workplaces by specified times, meaning their ability to minimize travel time is limited.

### Station Catchments
Our defined catchment areas also make strict assumptions about how far potential BART commuters are willing to walk or drive to the station. We used a half-mile walk distance as a baseline to construct station walk networks, but based on ability, environmental comfort, climate, topography, or personal preference, people may be willing to walk less or greater distances to BART. For driving, we defined a 15-minute drive time, but did not account for traffic during commuting hours or factors such as parking availability or cost. Biking and transit were not considered as travel modes to BART.

### Modifiable Areal Unit Problem (MAUP)

The Modifiable Areal Unit Problem (MAUP) describes how statistical relationships and spatial patterns may change depending on the geographic scale and boundaries used to aggregate data. In our analysis, changing from census block groups to census tracts could alter station catchment assignments, demographic compositions, and the observed relationship between income and accessibility losses. Therefore, our findings are conditional on our chosen geographic units and may not remain consistent under alternative spatial aggregation methods.

Our analysis was conducted primarily at the census block group level, which was the smallest geographic unit at which we could access LODES and ACS data to conduct our analysis. We attempted to minimize the issue of low granularity by using population-weighted centroids as the basis for our block group station assignment, but this does not represent the actual distribution of people within these block groups, or whether jobs and people are distributed differently within them. By looking at the catchment networks, it is clear that some areas that would be accessible by walking to stations are defined as outside their catchment areas, as a result of their population-weighted centroids snapping onto nodes outside the reachable station network.

The analysis uses 2023 employment and demographic data to evaluate a hypothetical 2027 service reduction scenario. Changes in housing development, employment distribution, population demographics, and remote work between these years could influence future transportation demand and accessibility. Holding these variables constant allows for a consistent comparison between service scenarios, but the results should not be interpreted as precise forecasts of employment accessibility in 2027.

## Reproducing This Analysis

Everything is in this repository. Raw data is not committed because the files are large; `analysis/data_download.py` fetches it from the original sources. A longer version of these steps is in [REPRODUCE.md](REPRODUCE.md).

**How the repository is organized**

- `analysis/` holds the Python modules: `data_download.py` (downloads the raw data), `pipeline.py` (the midterm cleaning and catchment functions) and `make_charts.py` (the ranked bar chart in Figure 2).
- `notebooks/` holds the full analysis. `data_exploration_processing_final.ipynb` runs the pipeline (catchments, routing and the service-cut scenarios) and `visualizations_final.ipynb` produces the results, maps and regression figures.
- `visualizations/` holds the charts, the regression figures and the interactive HTML maps shown on this page.
- Functions for the full analysis are defined in clearly labelled sections of the two notebooks, for example `assign_block_groups_to_catchment`, `route_all_pairs` and `calculate_od_accessibility`.

**Setup**

1. Install Python 3.12 and a Java runtime (version 21 or newer), which r5py needs for routing.
2. Create an environment and install the packages with pinned versions: `python -m venv .venv`, activate it, then `pip install -r requirements.txt`.
3. Copy `env.example` to `.env` and add a free Census API key (`CENSUS_API_KEY`) and a basemap key (`CARTO_DB_API_KEY`).

**Run, from the repository root, in this order**

1. `python analysis/data_download.py` downloads the Census, LODES, BART and OpenStreetMap data into `data/raw/`. The OpenStreetMap file is large, so allow several minutes.
2. Run `notebooks/data_exploration_processing_final.ipynb` with Restart & Run All. This step is slow because of the routing.
3. Run `notebooks/visualizations_final.ipynb` with Restart & Run All. It writes the maps and figures to `visualizations/`.
4. `python analysis/make_charts.py` redraws the bar chart from the station results.

**Where the data comes from:** LEHD LODES 2023 and Census TIGER/Line 2023 (census.gov), ACS 5-year estimates (Census API), BART GTFS (bart.gov) and OpenStreetMap (Geofabrik). The data table above lists what each source is used for.

## Conclusion
Job accessibility falls under the service cuts, but the degree of loss varies widely by cutoff and by station. At our 45-minute headline cutoff, riders who walk to BART lose 11.3% of accessible jobs (25,752 to 22,848) and riders who drive lose 14.9% (86,181 to 73,316). The loss is larger at 30 minutes (15.2% walking, 21.5% driving) and smaller at 60 minutes (6.1% and 9.3%), which is what we would expect if longer waits push trips just past a fixed cutoff. The losses are concentrated: 10 of 36 walk catchments and 15 of 48 drive catchments lose half or more of their accessible jobs, and the five largest losses account for 61% of the walking total and 50% of the driving total. The largest walking losses are at Ashby, El Cerrito Plaza, North Berkeley and Downtown Berkeley. Driving adds San Leandro, Lafayette and Castro Valley. By contrast, downtown Oakland stations and MacArthur lose under 1%. Adding the Phase 1 station closures raises the loss to 13.5% for walking and 19.9% for driving, so closures add to the losses, particularly for riders who drive.

Based on these results, we find no clear evidence that modeled employment accessibility losses are disproportionately concentrated in lower-income station catchments. Station-level job loss shows no significant correlation with catchment median income, and Figure 3 shows no monotonic pattern across income quartiles. The second lowest quarter loses the most (23.7% walking, 27.1% driving), while the lowest quarter loses 9.2% and 5.6%. Correlations with the share of Black and Hispanic residents are also weak. Considering 36 and 48 stations, however, we cannot rule out a modest association. Our result is the absence of clear evidence of a pattern, not necessarily evidence of equity. 

Catchment figures describe who lives near a station, not who rides it, so they cannot support conclusions about individual riders. Results depend on our block-group units, half-mile walkshed and 15-minute drive-shed (the MAUP). Only 37 of 49 stations have any block group within a half-mile walk, so our walking results say nothing about suburban end of line stations such as Antioch, Pittsburg/Bay Point, Fremont and Walnut Creek. Millbrae was excluded from paired comparisons because a valid post-reduction routing result was unavailable. Assigning a zero value would risk confusing missing data with a confirmed absence of accessible employment connections. This exclusion may influence the estimated regional accessibility losses.

**Policy implications.** If the system must reduce service, these results suggest:

- **Protect the high-loss corridors first.** Given the geographic concentration of accessibility losses, restoring service frequency or improving timed connections along the Berkeley, El Cerrito, Contra Costa, and East Bay corridors should be prioritized when evaluating potential mitigation strategies.
- **Treat driving access separately.** Drivers lose more than walkers at every cutoff, and closures widen the gap (driving loss rises from 14.9% to 19.9%, walking from 11.3% to 13.5%). Stations with high driving losses, such as Lafayette and Castro Valley, may need feeder service or timed transfers alongside any headway fix.
- **Don't use income alone to target mitigation.** Because losses do not track income, a demographic-only screen would miss several of the highest-loss stations. Use job loss and affected population together, and track demographic outcomes after implementation.
- **Collect rider-level data before finalizing.** BART ridership by origin, income and vehicle access would show who these losses actually reach.

**Open questions.** Which of the lost jobs are low-wage, and who holds them? Do riders at the highest-loss stations have workable alternatives to BART? Would a distance-decay measure change which stations look most affected? Does the income pattern hold in the closure scenario?

## AI Disclosure

We used Claude (Anthropic) and ChatGPT (OpenAI) to assist with some data cleaning, building reproducible code, and setting up our GitHub Pages site. We reviewed and tested all output.

References
Hand, D. J. (2020). Dark Data: Why What You Don't Know Matters. Princeton University Press.
U.S. Census Bureau. LEHD Origin-Destination Employment Statistics (LODES).
U.S. Census Bureau. TIGER/Line Shapefiles, 2023. American Community Survey 5-Year Estimates, 2023.
BART. General Transit Feed Specification data and 2027 Alternative Service Plan, https://www.bart.gov/sites/default/files/2026-02/FY27%20Alternative%20Service%20Plan_Resolution%20-%20Attachment%201.pdf.
Measure RTM, https://www.regionaltransitmeasure.com/.
