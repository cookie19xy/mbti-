import gradio as gr
print("Gradio version:", gr.__version__)
import inspect
params = list(inspect.signature(gr.Chatbot.__init__).parameters.keys())
print("Chatbot params:", params)
