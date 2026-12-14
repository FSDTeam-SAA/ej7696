import utils.http_session
import utils.transport
import utils.session
from email.mime import text
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
from asset.hyperparameters import hyper
from fastapi.responses import JSONResponse, FileResponse
from asset.config.gen_model import LoadGenModel
from asset.config.openai_model import LoadOpenAIModel
from asset.core.clear_data import CleanData
from asset.core.process_gemi3_response import get_text
#from asset.core.prompts import GenQuestionPrompt#, GenBookPrompt
from asset.service.check_question import CheckQuestionCount
from asset.service.get_model_response import GetModelResponse
from asset.service.merge_data import MergeData


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Anyone can access
    allow_credentials=True,
    allow_methods=["*"],          # ALL methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],   
)


load_dotenv()

# model = LoadGenModel()
model = LoadOpenAIModel()





def _generate_questions(question_type: str, ex_name, sheet_content, knowledge_content, n_question):
    try:
        status, text = GetModelResponse(
            model=model,
            ex_name=ex_name,
            sheet_content=sheet_content,
            knowledge_content=knowledge_content,
            n_question=n_question,
            question_type=question_type,
        )

        if not status:
            return JSONResponse(
                status_code=500,
                content={
                    'status': False,
                    'status_code': 500,
                    'text': text,
                },
            )

        s_count = 0
        while not status and s_count < 3:
            print(f"Retrying... Attempt {s_count + 1}")
            status, text = GetModelResponse(
                model=model,
                ex_name=ex_name,
                sheet_content=sheet_content,
                knowledge_content=knowledge_content,
                n_question=n_question,
                question_type=question_type,
            )
            s_count += 1

        count, response = CheckQuestionCount(response=text, n_question=n_question)
        if count != 0:
            status, new_data = GetModelResponse(
                model=model,
                ex_name=ex_name,
                sheet_content=sheet_content,
                knowledge_content=knowledge_content,
                n_question=count,
                question_type=question_type,
            )
            response = MergeData(previous=text, new=new_data)

        print('x' * 100)
        print(response)
        print('x' * 100)
        print("Number of question generated:", len(response))
        print('x' * 100)

        return JSONResponse(
            status_code=200,
            content={
                'status': True,
                'status_code': 200,
                'text': response,
            },
        )

    except Exception as ex:
        return JSONResponse(
            status_code=500,
            content={
                'status': False,
                'status_code': 500,
                'text': str(ex),
            },
        )


@app.post('/api/gen-single-choice-question/')
async def generate_single_choice_question(ex_name=Form(),
                                         sheet_content=Form(),
                                         knowledge_content=Form(),
                                         n_question: int = Form()):
    return _generate_questions(
        question_type='single_choice',
        ex_name=ex_name,
        sheet_content=sheet_content,
        knowledge_content=knowledge_content,
        n_question=n_question,
    )


@app.post('/api/gen-true-false-question/')
async def generate_true_false_question(ex_name=Form(),
                                       sheet_content=Form(),
                                       knowledge_content=Form(),
                                       n_question: int = Form()):
    return _generate_questions(
        question_type='true_false',
        ex_name=ex_name,
        sheet_content=sheet_content,
        knowledge_content=knowledge_content,
        n_question=n_question,
    )


@app.post('/api/gen-multiple-answer-question/')
async def generate_multiple_answer_question(ex_name=Form(),
                                            sheet_content=Form(),
                                            knowledge_content=Form(),
                                            n_question: int = Form()):
    return _generate_questions(
        question_type='multiple_answer',
        ex_name=ex_name,
        sheet_content=sheet_content,
        knowledge_content=knowledge_content,
        n_question=n_question,
    )


# @app.post('/api/gen-question/')
# async def generate_question(ex_name=Form(),
#                             sheet_content=Form(),
#                             knowledge_content=Form(),
#                             n_question: int = Form()):
#     return _generate_questions(
#         question_type='single_choice',
#         ex_name=ex_name,
#         sheet_content=sheet_content,
#         knowledge_content=knowledge_content,
#         n_question=n_question,
#     )


# @app.post('/api/gen-multiple-choice-question/')
# async def generate_multiple_choice_question(ex_name=Form(),
#                                             sheet_content=Form(),
#                                             knowledge_content=Form(),
#                                             n_question: int = Form()):
#     return _generate_questions(
#         question_type='single_choice',
#         ex_name=ex_name,
#         sheet_content=sheet_content,
#         knowledge_content=knowledge_content,
#         n_question=n_question,
#     )

"""
out_dir = hyper['output_dir']
os.makedirs(out_dir, exist_ok=True)

@app.post('/api/create-book/')
async def create_book(ex_name, sheet_content, knowledge_content):
    prompt = GenBookPrompt(ex_name=ex_name, sheet_content=sheet_content, 
                           knowledge_content=knowledge_content)
    
    try:
        response = model.invoke(prompt).content
        
        serial = len(os.listdir(out_dir))+1
        path = os.path.join(out_dir, f'response_{serial}.txt')
        with open(path, 'w') as file:
            file.write(response)
        
        message = JSONResponse(
            status_code=200,
            content={
                'status': True,
                'status_code': 200,
                'text': response
            }
        )
        return message
    
    except Exception as ex:
        message = JSONResponse(
            status_code=500,
            content={
                'status': False,
                'status_code': 500,
                'text': str(ex)
            }
        )
        return message


@app.get('/api/view-responses/')
async def gen_question():
    dirs = [os.path.join(out_dir, p) for p in os.listdir(out_dir)]

    print(dirs)
    response = []
    for d in dirs:
        with open(d, 'r') as f:
            data = f.read()
        response.append(data)


    message = JSONResponse(
        status_code=200,
        content={
            'status': True,
            'status_code': 200,
            'text': response
        }
    )

    return message


@app.post('/api/load_book/')
def load_book():
    f_path = r'data\response\response_1.txt'
    f_name = os.path.split(f_path)[-1]
    return FileResponse(
        path=f_path,
        media_type='text',
        filename=f_name
    )

"""