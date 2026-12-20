# TicketRoute - AI support request classification

**NSSA-102 AI & Contemporary Computing - Final Project**

TicketRoute helps a small support team route short English customer messages to Billing and payments, Technical support, Account access, Product and service questions, or General support. If the top score is too low or close to the runner-up, it recommends human review.

## Model and architecture

- Hugging Face model: [MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33](https://huggingface.co/MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33)
- Exact revision: 262ae02f29173eec1c250f90804dc7edc677dcff
- Task: zero-shot classification using natural-language inference.
- MIT-licensed model, with approximately 87 MB of quantized ONNX weights.
- Python, Hugging Face Tokenizers, ONNX Runtime (CPU), NumPy, Gradio and Docker.
- Docker downloads the model at build time and runs the service on port 7860. Inference is entirely local to the container and can run offline.

## Docker Hub

Repository: https://hub.docker.com/r/maliiiiii/ticketroute

After the publishing workflow completes, run:

    docker run --rm -p 7860:7860 maliiiiii/ticketroute:latest

Open http://localhost:7860. Enter an anonymous message and choose Classify request. The app returns the suggested route and relative model scores.

To build locally:

    docker build -t ticketroute:local .
    docker run --rm -p 7860:7860 ticketroute:local

## Testing

    python -m unittest discover -s tests -v
    docker run --rm --network none --entrypoint python ticketroute:local smoke_test.py

GitHub Actions builds the Docker image, runs validation tests and the offline model smoke test, starts Gradio, and calls the API. It publishes the image only on successful tests. The first run completed successfully in the cloud.

## Safe use and limitations

The server rejects blank inputs, inputs over 800 characters, and common email, phone, card-number or credential patterns. No database, flagging, uploaded files, or persistent conversation history is implemented. Use synthetic/anonymized messages; the pattern checks cannot identify all personal data. Model scores are not calibrated probabilities. Human review is recommended on uncertain messages. The hosting provider may keep infrastructure logs.

## Cloud hosting

The Docker image is designed for a free Render web service. Render supplies a public HTTPS hostname and uses the PORT environment variable. Free service instances may sleep between visits, so check the site before presenting.

## CONTRIBUTIONS

- Project requester: provided the assignment, project direction and submission coordination.
- ChatGPT: assisted in preparing the concept, application code, tests, Dockerfile, publishing workflow and pitch deck.
- Other group members: confirm names and record actual roles before submitting. No other individual contributions were verified.
