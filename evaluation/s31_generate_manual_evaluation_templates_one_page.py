import logging
import json
import sys
import torch
import gc
import os
from os.path import join
sys.path.append('.')
from llm_mgmt.pipeline_mgmt import get_gpu_pipeline, query_model
from pipeline.config import MANUAL_EVALUATION_TEMPLATE_FILE_NAME_ONE_PAGE, MANUAL_EVALUATION_PATH
from pipeline.config import EVALUATED_NEWS_ITEMS_FILE_NAME, RESULTS_PATH
from pipeline.config import RESULTS_FILE_NAME
from pipeline.config import MANUALLY_EVALUATED_NEWS_ITEMS
from pipeline.config import ROOT_LOGGER_ID
from pipeline.json_helpers import extract_json
from llm_mgmt.llm_ollama_mgmt import O_GEMMA_LABEL, O_DEEPSEEK_R1_32B_LABEL, O_GEMMA3_27B_MODEL_NAME, O_DEEPSEEK_R1_LABEL
from llm_mgmt.llm_deepseek_r1_mgmt import DEEPSEEK_R1_LABEL
from prompt_library.manual_evaluation_template_generation.z1_extract_arguments import PROMPT as EXTRACT_ARGUMENTS_PROMPT
from prompt_library.manual_evaluation_template_generation.z1_extract_arguments import QUERY_TEXT as EXTRACT_ARGUMENTS_QUERY_TEXT


LOGGING_LEVEL = logging.INFO
logging.basicConfig(format='%(levelname)s : %(message)s', level=LOGGING_LEVEL)
logger = logging.getLogger(ROOT_LOGGER_ID)
logger.setLevel(LOGGING_LEVEL)

MODE_ITEM_CRITERIAS = "inr_inc_ic"
MODE_ITEM_TRIPLETS_CRITERIAS = "itnc_itc"
MODE_TRIPLET_CRITERIAS = "cea_aee_moue"
MODE_ALL = "all"

def export_template(evaluated_model_label=None, auxiliar_model_name=None, mode=None):

    data_file = join(RESULTS_PATH, EVALUATED_NEWS_ITEMS_FILE_NAME % evaluated_model_label)

    if not os.path.exists(data_file):
        return

    pipeline = None
    gc.collect()
    with torch.no_grad():
        torch.cuda.empty_cache()

    pipeline, _ = get_gpu_pipeline(model_name=auxiliar_model_name)

    with open(data_file, encoding="utf-8") as json_file:
        items = json.load(json_file)

    with open(join(MANUAL_EVALUATION_PATH, MANUAL_EVALUATION_TEMPLATE_FILE_NAME_ONE_PAGE % (mode, evaluated_model_label)), "w", encoding="utf-8") as write_file:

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
                write_file.write("- OK [ _ ] NOK [ _ ] => Non-redundancy" + "  \n")
                write_file.write("- OK [ _ ] NOK [ _ ] => Non-contradiction" + "  \n")
                write_file.write("- OK [ _ ] NOK [ _ ] => Coverage" + "  \n")

                write_file.write("  \n")

            if mode in [MODE_ITEM_TRIPLETS_CRITERIAS, MODE_ALL]:
                write_file.write("**Final explanation vs triplets explanation evaluation:**" + "  \n")
                write_file.write("- OK [ _ ] NOK [ _ ] => Item-triplets non-contradiction" + "  \n")
                write_file.write("- OK [ _ ] NOK [ _ ] => Item-triplets coverage" + "  \n")

                write_file.write("  \n")


            if mode in [MODE_ITEM_CRITERIAS, MODE_ALL]:
            
                write_file.write("**Reference Explanation:** " + item["original_reasoning_text"] + "  \n")          

                logging.info("Generating template for item %s and model %s...", item["item_id"], evaluated_model_label)
                            
                prompt = EXTRACT_ARGUMENTS_PROMPT
                query_text = EXTRACT_ARGUMENTS_QUERY_TEXT % (item["original_reasoning_text"])

                _, response_text = query_model(prompt, query_text, pipeline, model_name=auxiliar_model_name)
                logging.debug("Extracting arguments from reference explanation: %s", response_text)

                response_json = extract_json(response_text)
                response_json = response_json[-1]

                for key in response_json["extracted arguments"]:
                    write_file.write("- [ _ ] " + "**" + key + ":** " + response_json["extracted arguments"][key] + "  \n")

                write_file.write("  \n")

            if mode in [MODE_ITEM_CRITERIAS, MODE_ITEM_TRIPLETS_CRITERIAS, MODE_ALL]:

                write_file.write("**Generated (final) explanation:** " + item["justification"] + "  \n")                  

                prompt = EXTRACT_ARGUMENTS_PROMPT
                query_text = EXTRACT_ARGUMENTS_QUERY_TEXT % (item["justification"])

                _, response_text = query_model(prompt, query_text, pipeline, model_name=auxiliar_model_name)
                logging.debug("Extracting arguments from final explanation: %s", response_text)

                response_json = extract_json(response_text)
                response_json = response_json[-1]

                for key in response_json["extracted arguments"]:
                    write_file.write("- [ _ ] " + "**" + key + ":** " + response_json["extracted arguments"][key] + "  \n")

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
                        write_file.write("    - OK [ _ ] NOK [ _ ] => Claim-evidence alignment" + "  \n")
                        write_file.write("    - OK [ _ ] NOK [ _ ] => Additional elements error" + "  \n")
                        write_file.write("    - OK [ _ ] NOK [ _ ] => Misuse of unreliable evidence" + "  \n")

                        write_file.write("  \n")                    

                    if mode in [MODE_ALL]:        
                        write_file.write("  - " + "OK [ _ ] NOK [ _ ] **Claim/Triplet:** " + triplet["subject"] + " --- " + triplet["predicate"] + " --- " + triplet["object"] + "  \n")                    
                        write_file.write("  - " + "OK [ _ ] NOK [ _ ] **Closed Question:** " + triplet["closed_question"] + "  \n")                    

                    if mode in [MODE_ITEM_TRIPLETS_CRITERIAS, MODE_TRIPLET_CRITERIAS]:
                        write_file.write("  - " + "**Closed Question:** " + triplet["closed_question"] + "  \n")                    

                    if mode in [MODE_ITEM_TRIPLETS_CRITERIAS, MODE_TRIPLET_CRITERIAS, MODE_ALL]:        
                        write_file.write("  - **Explanation:** " + triplet["reasoning_for_the_answer_given"] + "  \n")

                        prompt = EXTRACT_ARGUMENTS_PROMPT
                        query_text = EXTRACT_ARGUMENTS_QUERY_TEXT % (triplet["reasoning_for_the_answer_given"])

                        _, response_text = query_model(prompt, query_text, pipeline, model_name=auxiliar_model_name)
                        logging.debug("Extracting arguments from intermediate explanation: %s", response_text)

                        response_json = extract_json(response_text)
                        response_json = response_json[-1]

                        for key in response_json["extracted arguments"]:
                            write_file.write("    - [ _ ] " + "**" + key + ":** " + response_json["extracted arguments"][key] + "  \n")

                        write_file.write("  \n")                    
                       
                    if mode in [MODE_TRIPLET_CRITERIAS, MODE_ALL]:        

                        write_file.write("  \n")                    

                        write_file.write("  - " + "**Selected Evicence:** " + "  \n")
                        search_result_no = 0
                        search_results = triplet["selected_search_results"]
                        for search_result in search_results:
                            search_result_no += 1

                            credibility = "neutral"
                            if search_result["url_credibility"] > 0:
                                credibility = "reliable"
                            if search_result["url_credibility"] < 0:
                                credibility = "unreliable"

                            search_result_id = f"Source {search_result_no} ({credibility})"
                            search_result_body = search_result["body"]
                            
                            write_file.write("    - OK [ _ ] NOK [ _ ] " + "**" + search_result_id + ":** " + search_result_body + "  \n")


                        write_file.write("  - " + "**Evicence Found:** " + "  \n")
                        search_result_no = 0
                        search_results = triplet["search_results"]
                        for search_result in search_results:
                            search_result_no += 1

                            credibility = "neutral"
                            if search_result["url_credibility"] > 0:
                                credibility = "reliable"
                            if search_result["url_credibility"] < 0:
                                credibility = "unreliable"

                            search_result_id = f"Source {search_result_no} ({credibility})"
                            search_result_body = search_result["body"]
                            
                            write_file.write("    - [ _ ] " + "**" + search_result_id + ":** " + search_result_body + "  \n")
            


if __name__ == '__main__':
    export_template(evaluated_model_label=O_GEMMA_LABEL, auxiliar_model_name=O_GEMMA3_27B_MODEL_NAME, mode=MODE_ITEM_CRITERIAS)
    export_template(evaluated_model_label=O_GEMMA_LABEL, auxiliar_model_name=O_GEMMA3_27B_MODEL_NAME, mode=MODE_ITEM_TRIPLETS_CRITERIAS)
    export_template(evaluated_model_label=O_GEMMA_LABEL, auxiliar_model_name=O_GEMMA3_27B_MODEL_NAME, mode=MODE_TRIPLET_CRITERIAS)

    # export_template(evaluated_model_label=DEEPSEEK_R1_LABEL, auxiliar_model_name=O_GEMMA3_27B_MODEL_NAME, mode=MODE_ITEM_CRITERIAS)
    # export_template(evaluated_model_label=DEEPSEEK_R1_LABEL, auxiliar_model_name=O_GEMMA3_27B_MODEL_NAME, mode=MODE_ITEM_TRIPLETS_CRITERIAS)
    # export_template(evaluated_model_label=DEEPSEEK_R1_LABEL, auxiliar_model_name=O_GEMMA3_27B_MODEL_NAME, mode=MODE_TRIPLET_CRITERIAS)

    export_template(evaluated_model_label=O_DEEPSEEK_R1_LABEL, auxiliar_model_name=O_GEMMA3_27B_MODEL_NAME, mode=MODE_ITEM_CRITERIAS)
    export_template(evaluated_model_label=O_DEEPSEEK_R1_LABEL, auxiliar_model_name=O_GEMMA3_27B_MODEL_NAME, mode=MODE_ITEM_TRIPLETS_CRITERIAS)
    export_template(evaluated_model_label=O_DEEPSEEK_R1_LABEL, auxiliar_model_name=O_GEMMA3_27B_MODEL_NAME, mode=MODE_TRIPLET_CRITERIAS)
