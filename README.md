
# Coach Photo Orchestrator - Mini Project (FastAPI)

Task: POST `/api/coach/photo` that persists an image, calls a local vision stub,
maps detected names to canonical dishes, computes macros and returns meal payload.

## Files
- `app/main.py` - FastAPI application
- `app/utils.py` - helpers (vision stub, taxonomy lookup, save)
- `app/schemas.py` - Pydantic response schemas
- `data/taxonomy.json` - provided test taxonomy
- `requirements.txt` - deps
- `tests/test_api.py` - simple tests
- `uploads/` - where uploaded files are stored

## Run (local)
1. Create a virtualenv, install requirements:
   ```
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Start the server:
   ```
   ./run.sh
   ```


1. In the Swagger UI:
- Find the **POST `/api/coach/photo`** endpoint.
- Click **Try it out**.
- Upload an image file using the file picker.
- (Optional) Add query parameters like `mealSlot=breakfast`.
- Click **Execute**.

2. The response section will show:
- `status code` (200 for success, 400/413 for errors)
- Response JSON including `mealId`, `items`, `totals`, `remainingDaily`, and optionally `mealSlot`.

3. You can test other endpoints like **POST `/api/vision/upload`** similarly.

 Tip: You can also view the raw OpenAPI schema at:
> ```
> http://localhost:8000/openapi.json
> ```


## Notes
- Vision is simulated: returns 1-2 random dishes from taxonomy.
- Images are stored under `uploads/YYYY/MM/` with hashed filenames.
- Macro scaling rule: scaled = round(macros_per_100g * grams / 100, 1)
- Remaining daily targets: calories 1800, protein 110g, carbs 200g, fat 60g, fiber 25g.
- Basic validation for file type and max size (10MB).

## Tests
Run:
```
pytest -q
```
