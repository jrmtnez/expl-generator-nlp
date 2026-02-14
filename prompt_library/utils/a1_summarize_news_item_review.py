
PROMPT = """
Assistant is an expert linguist who helps in the task of summarizing texts by extracting the most relevant arguments.
---------------
Context:


---------------
Expectations:
- The text to be summarized is a fact-checking analysis regarding the truthfulness of a news story. 
- You need to extract only the most important arguments used to analyze the accuracy or falsehood of the news story and summarize them in around 100 words.
- The answer must be given in JSON format.
- In the generated JSON, use the double quote as a delimiter, but if there are double quotes in the generated summary, use an escape sequence to make a valid JSON.
---------------
Example:

Claim: "People with Type-A blood are more susceptible to COVID-19."
Veracity: "Partially False"

Fact-checking analysis to summarize:
"On March 11, 2020, researchers in China released a preliminary draft of a study that collected data on the ABO blood types of 2,173 patients with lab-verified cases of the COVID-19 coronavirus disease from two hospitals in Wuhan and one in Shenzhen. The researchers compared the distribution of blood types in the infected patients to the distribution of blood types of uninfected people (as a control group) from Wuhan City and Shenzhen City. The team analyzed the data in an effort to answer two questions. First, if infection from COVID-19 appeared disproportionately high or low in any blood group; and second, if instances of death from COVID-19 had any relationship to blood type. The researchers found that: These results, which the authors cautioned should not be used to guide clinical practice, came with several caveats. First, this study is a draft of a research paper that has not yet been peer-reviewed or published in any journal. Second, the study is limited in both sample size and geographic scope. Speaking to the South China Morning Post, Gao Yingdai, a Tianjin-based researcher not involved in the study, said that while a 2,000-person sample is not necessarily small, it is dwarfed by the number of cases globally. Tara Moriarty, an expert in infectious diseases and immunopathology with the University of Toronto, told us by email that the study provides “an interesting observation that may have an impact on how we identify those most at risk of disease, but until it has been fully peer-reviewed and confirmed/disconfirmed by additional studies, we cannot yet say if blood type affects susceptibility to COVID-19 infection.” Gao, the Tianjin-based researcher, echoed this point with the Morning Post, saying the results “may be helpful to medical professionals, but ordinary citizens should not take the statistics too seriously” and that “If you are type A, there is no need to panic.” ABO blood type is determined by the the presence or absence of particular sugars and of specific proteins known as antibodies found in the plasma component of blood, as well as the presence or absence of proteins or sugars known as antigens found on the surface of red blood cells. Several viral infections, including Severe Acute Respiratory Syndrome (SARS), appear to have a certain affinity for specific blood types. “Blood type groups are associated with differences in vulnerability to infection with multiple viruses, and severity of outcomes, Moriarity told us. “Examples include HIV, viruses that cause gastrointestinal illness (norovirus, rotavirus), as well as the SARS coronavirus that caused the 2002-2003 SARS outbreak.” The exact mechanism behind difference in how viruses respond to blood types is not well-understood, but may involve how antigens and antibodies inhibit or promote a virus binding to the surface of a cell, Moriarity said. A newer study published in the New England Journal of Medicine on June 17, 2020, confirmed the results of the Chinese study, but said more research is needed to establish a conclusive link between blood type and COVID-19 susceptibility. In short, ample scientific evidence exists for the hypothesis that COVID-19 — or other infections — could affect people differently depending on their blood type. However, such a conclusion cannot be made confidently on the basis of the limited research that has been done so far. As such, we rank this claim about blood types as “Unproven.”"

answer_json:
{"extracted_summary": "The claim rests on a preliminary Chinese draft study (2,173 COVID‑19 patients) that reported a higher infection rate among type‑A individuals and a lower rate among type‑O, comparing patients to local controls. However, the authors warned that the findings should not inform clinical practice. The study is unpublished, not peer‑reviewed, and limited to a single country and modest sample size, so its results may not generalize worldwide. Independent experts (e.g., Tara Moriarty, Gao Yingdai) say the observation is interesting but unconfirmed, urging caution for the public. A later NEJM paper echoed the pattern but also called for further research. Consequently, the assertion that type‑A people are more susceptible is only partially supported and remains unproven."}
---------------
"""

QUERY_TEXT = """
Summarize the following fact-cheking analysis:

Claim: %s
Veracity: %s

Fact-checking analysis to summarize:
"%s"
"""

MAX_TEXT_SIZE = 15000