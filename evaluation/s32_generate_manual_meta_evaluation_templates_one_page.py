import logging
import json
import sys
import torch
import gc
import os
from os.path import join
sys.path.append('.')
from pipeline.config import MANUAL_META_EVALUATION_TEMPLATE_FILE_NAME_ONE_PAGE, MANUAL_EVALUATION_PATH
from pipeline.config import RESULTS_FILE_NAME, RESULTS_PATH
from pipeline.config import MANUALLY_EVALUATED_NEWS_ITEMS
from pipeline.config import ROOT_LOGGER_ID
from llm_mgmt.llm_ollama_mgmt import O_GEMMA_LABEL, O_DEEPSEEK_R1_LABEL 
from llm_mgmt.llm_ollama_mgmt import O_GEMMA3_27B_LABEL, O_DEEPSEEK_R1_32B_LABEL
from llm_mgmt.llm_deepseek_r1_mgmt import DEEPSEEK_R1_LABEL


LOGGING_LEVEL = logging.INFO
logging.basicConfig(format='%(levelname)s : %(message)s', level=LOGGING_LEVEL)
logger = logging.getLogger(ROOT_LOGGER_ID)
logger.setLevel(LOGGING_LEVEL)

MODE_ITEM_CRITERIAS = "inr_inc_ic"
MODE_ITEM_TRIPLETS_CRITERIAS = "itnc_itc"
MODE_TRIPLET_CRITERIAS = "cea_aee_moue"
MODE_ALL = "all"

def export_template(evaluated_model_label=None, evaluator_model=None, mode=None):

    data_file = join(RESULTS_PATH, RESULTS_FILE_NAME % (evaluated_model_label, evaluator_model))

    if not os.path.exists(data_file):
        return

    with open(data_file, encoding="utf-8") as json_file:
        items = json.load(json_file)

    with open(join(MANUAL_EVALUATION_PATH, MANUAL_META_EVALUATION_TEMPLATE_FILE_NAME_ONE_PAGE % (evaluator_model, mode, evaluated_model_label)), "w", encoding="utf-8") as write_file:

        for item in items:

            if item["item_id"] not in MANUALLY_EVALUATED_NEWS_ITEMS:
                continue        

            # if item["item_id"] not in [166]:
            #     continue        


            write_file.write("## " + "**News Item:** " + str(item["item_id"]) + " - **Model:** " + evaluated_model_label +  "  \n")                       
            write_file.write("**Claim:** " + item["claim"] + "  \n")
            write_file.write("**Class:** " + item["item_class"] + "  \n")          

            if mode in [MODE_ITEM_CRITERIAS, MODE_ALL]:                                                                   

                write_file.write("**Generated final explanation evaluation:**" + "  \n")

                item_non_redundancy_result = item[evaluator_model + "_item_non_redundancy_auto"]
                write_file.write(f"- Non-redundancy: {item_non_redundancy_result}" + "  \n")
                
                if item.get(evaluator_model + "_non_redundancy_analysis_auto"):
                    item_non_redundancy_analysis = item[evaluator_model + "_non_redundancy_analysis_auto"]                
                    write_file.write(f"- Non-redundancy analysis: {item_non_redundancy_analysis}" + "  \n")
                
                item_non_contradiction_result = item[evaluator_model + "_item_non_contradiction_auto"]
                write_file.write(f"- Non-contradiction: {item_non_contradiction_result}" + "  \n")

                if item.get(evaluator_model + "_non_contradiction_analysis_auto"):
                    item_non_contradiction_analysis = item[evaluator_model + "_non_contradiction_analysis_auto"]
                    write_file.write(f"- Non-contradiction analysis: {item_non_contradiction_analysis}" + "  \n")
                
                item_coverage_result = item[evaluator_model + "_item_coverage_main_argument_auto"]
                write_file.write(f"- Coverage: {item_coverage_result}" + "  \n")

                if item.get(evaluator_model + "_item_coverage_main_argument_analysis_auto"):
                    item_coverage_analysis = item[evaluator_model + "_item_coverage_main_argument_analysis_auto"]
                    write_file.write(f"- Coverage analysis: {item_coverage_analysis}" + "  \n")

                write_file.write("  \n")

            if mode in [MODE_ITEM_TRIPLETS_CRITERIAS, MODE_ALL]:
                write_file.write("**Final explanation vs triplets explanation evaluation:**" + "  \n")
                
                item_triplets_non_contradiction_result = item[evaluator_model + "_non_contradiction_auto"]
                write_file.write(f"- Item-triplets non-contradiction: {item_triplets_non_contradiction_result}" + "  \n")
                
                item_triplets_non_contradiction_analysis = item[evaluator_model + "_non_contradiction_analysis_auto"]
                write_file.write(f"- Item-triplets non-contradiction analysis: {item_triplets_non_contradiction_analysis}" + "  \n")
                
                item_triplets_coverage_result = item[evaluator_model + "_coverage_auto"]
                write_file.write(f"- Item-triplets coverage: {item_triplets_coverage_result}" + "  \n")
                
                item_triplets_coverage_analysis = item[evaluator_model + "_coverage_analysis_auto"]
                write_file.write(f"- Item-triplets coverage analysis: {item_triplets_coverage_analysis}" + "  \n")

                write_file.write("  \n")


            if mode in [MODE_ITEM_CRITERIAS, MODE_ALL]:
            
                write_file.write("**Reference Explanation:** " + item["original_reasoning_text"] + "  \n")          

                write_file.write("  \n")

            if mode in [MODE_ITEM_CRITERIAS, MODE_ITEM_TRIPLETS_CRITERIAS, MODE_ALL]:

                write_file.write("**Generated (final) explanation:** " + item["justification"] + "  \n")                  

                write_file.write("  \n")


            if mode in [MODE_ALL]:        
                write_file.write("**Sentences:**" + "  \n")

            fr_sentences = item["fr_sentences"]
            for sentence in fr_sentences:

                if mode in [MODE_ALL]:        
                    write_file.write("---  \n")                
                    write_file.write("---  \n")                
                    write_file.write("- " + "**Sentence:** " + sentence["sentence_text"] + "  \n")
                    write_file.write("- " + "**Triplets:**" + "  \n")

                triplets = sentence["triplets"]
                for triplet in triplets:

                    if mode in [MODE_TRIPLET_CRITERIAS, MODE_ALL]:        
                        write_file.write("---  \n")                

                    if mode in [MODE_TRIPLET_CRITERIAS, MODE_ALL]:        
                        write_file.write("  - **Generated (intermediate) explanation evaluation:**" + "  \n")
                        
                        claim_evidence_non_contradiction_result = triplet[evaluator_model + "_non_contradiction_auto"]
                        write_file.write(f"    - Claim-evidence alignment: {claim_evidence_non_contradiction_result}" + "  \n")

                        if triplet.get(evaluator_model + "_non_contradiction_analysis_auto"):
                            claim_evidence_non_contradiction_analysis = triplet[evaluator_model + "_non_contradiction_analysis_auto"]
                            write_file.write(f"    - Claim-evidence alignment analysis: {claim_evidence_non_contradiction_analysis}" + "  \n")
                        
                        additional_elements_error_result = triplet[evaluator_model + "_additional_elements_error_auto"]
                        write_file.write(f"    - Additional elements error: {additional_elements_error_result}" + "  \n")

                        if triplet.get(evaluator_model + "_additional_elements_error_analysis_auto"):
                            additional_elements_error_analysis = triplet[evaluator_model + "_additional_elements_error_analysis_auto"]
                            write_file.write(f"    - Additional elements error analysis: {additional_elements_error_analysis}" + "  \n")

                        misuse_unreliable_evidence_result = triplet[evaluator_model + "_misuse_unreliable_evidence_auto"]
                        write_file.write(f"    - Misuse of unreliable evidence: {misuse_unreliable_evidence_result}" + "  \n")

                        if triplet.get(evaluator_model + "_misuse_unreliable_evidence_analysis_auto"):
                            misuse_unreliable_evidence_analysis = triplet[evaluator_model + "_misuse_unreliable_evidence_analysis_auto"]
                            write_file.write(f"    - Misuse of unreliable evidence analysis: {misuse_unreliable_evidence_analysis}" + "  \n")

                        write_file.write("  \n")                    

                    if mode in [MODE_ITEM_TRIPLETS_CRITERIAS, MODE_TRIPLET_CRITERIAS]:
                        write_file.write("  - " + "**Claim:** " + triplet["claim"] + "  \n")                    

                    if mode in [MODE_ITEM_TRIPLETS_CRITERIAS, MODE_TRIPLET_CRITERIAS, MODE_ALL]:        
                        write_file.write("  - **Explanation:** " + triplet["explanation"] + "  \n")

                        write_file.write("  \n")                    
                       
                    if mode in [MODE_TRIPLET_CRITERIAS, MODE_ALL]:        

                        write_file.write("  \n")                    

                        write_file.write("  - " + "**Selected Evicence:** " + "  \n")
                        evidence_list = triplet["evidence"]
                        for evidence_item in evidence_list:
                            evidence_content = evidence_list.get(evidence_item)
                            write_file.write(f"    - {evidence_item}: {evidence_content}" + "  \n")
           


if __name__ == '__main__':
    export_template(evaluated_model_label=O_GEMMA_LABEL, evaluator_model=O_GEMMA3_27B_LABEL, mode=MODE_ITEM_CRITERIAS)
    export_template(evaluated_model_label=O_GEMMA_LABEL, evaluator_model=O_GEMMA3_27B_LABEL, mode=MODE_ITEM_TRIPLETS_CRITERIAS)
    export_template(evaluated_model_label=O_GEMMA_LABEL, evaluator_model=O_GEMMA3_27B_LABEL, mode=MODE_TRIPLET_CRITERIAS)

    export_template(evaluated_model_label=O_DEEPSEEK_R1_LABEL, evaluator_model=O_GEMMA3_27B_LABEL, mode=MODE_ITEM_CRITERIAS)
    export_template(evaluated_model_label=O_DEEPSEEK_R1_LABEL, evaluator_model=O_GEMMA3_27B_LABEL, mode=MODE_ITEM_TRIPLETS_CRITERIAS)
    export_template(evaluated_model_label=O_DEEPSEEK_R1_LABEL, evaluator_model=O_GEMMA3_27B_LABEL, mode=MODE_TRIPLET_CRITERIAS)

    export_template(evaluated_model_label=O_GEMMA_LABEL, evaluator_model=O_DEEPSEEK_R1_32B_LABEL, mode=MODE_ITEM_CRITERIAS)
    export_template(evaluated_model_label=O_GEMMA_LABEL, evaluator_model=O_DEEPSEEK_R1_32B_LABEL, mode=MODE_ITEM_TRIPLETS_CRITERIAS)
    export_template(evaluated_model_label=O_GEMMA_LABEL, evaluator_model=O_DEEPSEEK_R1_32B_LABEL, mode=MODE_TRIPLET_CRITERIAS)

    export_template(evaluated_model_label=O_DEEPSEEK_R1_LABEL, evaluator_model=O_DEEPSEEK_R1_32B_LABEL, mode=MODE_ITEM_CRITERIAS)
    export_template(evaluated_model_label=O_DEEPSEEK_R1_LABEL, evaluator_model=O_DEEPSEEK_R1_32B_LABEL, mode=MODE_ITEM_TRIPLETS_CRITERIAS)
    export_template(evaluated_model_label=O_DEEPSEEK_R1_LABEL, evaluator_model=O_DEEPSEEK_R1_32B_LABEL, mode=MODE_TRIPLET_CRITERIAS)
