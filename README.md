# 🧶 Kauriosity: Smart Textile Upcycler

**Kauriosity** is an AI-powered textile analysis and upcycling platform. It combines local deep learning for specialized fabric identification (TextileNet) with high-speed LLMs (Groq) to provide creative upcycling suggestions and direct shopping links.

![App Screenshot](https://via.placeholder.com/800x400?text=Kauriosity+Smart+Textile+Upcycler)

## 🚀 Key Features

- **Hybrid Detection Engine**: 
  - **TextileNet (Local)**: Specialized ResNet18 model for fiber-level weave analysis (27 categories).
  - **Vision AI (Cloud)**: Groq-powered Llama-4 Scout for global object recognition and color detection.
- **Dynamic Suggestions**: AI-generated upcycling ideas tailored to the detected fabric and color.
- **Live Shopping Hub**: Direct integration with Indian e-commerce sites (**Amazon.in**, **Myntra**) to buy similar upcycled products.
- **Visual Reference Library**: Displays real samples from the TextileNet dataset for visual confirmation.

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Deep Learning**: PyTorch (ResNet18)
- **LLM API**: Groq (Llama-3.1 & Llama-4 Scout)
- **Web Intelligence**: `ddgs` (DuckDuckGo Search) for live product previews.

## 📦 Installation & Setup

1. **Clone the project**:
   ```bash
   git clone <repository-url>
   cd ai-textile
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**:
   Create a `.env` file in the root directory and add your Groq API Key:
   ```env
   GROQ_API_KEY=your_api_key_here
   ```

4. **Model Weights**:
   Ensure `textilenet_resnet18.pth` is present in the root directory for local fabric classification.

## 🖥️ Running the App

```bash
streamlit run app.py
```

## 🏗️ Project Structure

- `app.py`: Main Streamlit application and UI logic.
- `textilenet_utility.py`: Local model architecture and inference logic.
- `dynamic_utils.py`: Web search fetching and shopping link generation.
- `dataset_unzipped/`: Local reference library samples.

---
Developed as part of the advanced AI Textile Upcycling project.
