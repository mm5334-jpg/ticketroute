# TicketRoute - AI support request classification

**NSSA-102 AI & Contemporary Computing - Final Project**  
**Group:** Mal Mulolli, Jon Kabashi, Blina Kasumi

- Public application: https://ticketroute-nssa102.onrender.com
- Docker Hub: https://hub.docker.com/r/maliiiiii/ticketroute
- GitHub: https://github.com/mm5334-jpg/ticketroute

TicketRoute helps small support teams route short English customer messages to Billing and payments, Technical support, Account access, Product and service questions, or General support. If the top score is too low or close to the runner-up, it recommends human review.

## Model and architecture
- Hugging Face model: [MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33](https://huggingface.co/MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33)
- Exact revision: 262ae02f29173eec1c250f90804dc7edc677dcff
- Task: zero-shot classification using natural-language inference.
- MIT-licensed model, with approximately 87 MB of quantized ONNX weights.
- Python, Hugging Face Tokenizers, ONNX Runtime (CPU), NumPy, Gradio and Docker.
- Docker downloads the model at build time and runs the service on port 7860. Inference is entirely local to the container and can run offline.

## Docker Hub
The public image is published and contains the app and model. Run:

```sh
docker run --rm -p 7860:7860 maliiiiii/ticketroute:latest
```

Open http://localhost:7860. Enter an anonymous message and choose **Classify request**. The app returns the suggested route and relative model scores.

To build locally:

```sh
docker build -t ticketroute:local .
docker run --rm -p 7860:7860 ticketroute:local
```

## Testing

```sh
python -m unittest discover -s tests -v
docker run --rm --network none --entrypoint python ticketroute:local smoke_test.py
```

GitHub Actions builds the Docker image, runs validation tests and the offline model smoke test, starts Gradio on a forwarded port, and calls the API. The [initial test run](https://github.com/mm5334-jpg/ticketroute/actions/runs/50668251131) passed. The tested public image was published to Docker Hub and deployed to Render on December 20, 2026.

Live application checks:
- “My subscription was charged twice this month.” → Billing and payments (94% relative score).
- “The app crashes every time I upload a photo.” → Technical support (97% relative score).
- A message containing a fictional email address was rejected.

## Safe use and limitations
The server rejects blank inputs, inputs over 800 characters, and common email, phone, card-number or credential patterns. No database, flagging, uploaded files, or persistent conversation history is implemented. Use synthetic/anonymized messages; the pattern checks cannot identify all personal data. Model scores are not calibrated probabilities. Human review is recommended on uncertain messages. The hosting provider may keep infrastructure logs.

## Cloud hosting
The service is live at https://ticketroute-nssa102.onrender.com on Render's free web service plan. Render supplies a public HTTPS hostname and uses the PORT environment variable. Free service instances may sleep between visits, so open the app before presenting and allow it to wake up.

## CONTRIBUTIONS
- Mal Mulolli, Jon Kabashi, and Blina Kasumi: confirmed group members for the NSSA-102 final project.
- Project requester: supplied the assignment requirements, project direction, group membership and coordinated account permissions and submission preparation.
- ChatGPT: assisted in developing the concept, application, tests, Dockerfile, CI workflow, deployment and pitch deck.
- Individual member-specific implementation contributions were not independently verified; this section does not attribute unverified work to any student.
