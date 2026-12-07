# Agentic CAD Assistant

**Natural Language-Driven Parametric CAD Design with LLMs and SolidCraft**

An agentic AI proof of concept for generating, modifying, inspecting and validating parametric CAD models through natural language instructions.

The project combines a local large language model, structured tool calling, SolidCraft CLI, the Model Context Protocol (MCP) and deterministic geometric validation.

## 1. Project Overview

Traditional CAD workflows require users to manually construct geometric features, define constraints and manage parametric dependencies.

This project explores how an LLM-powered agent can assist engineers by translating natural language requirements into executable CAD operations.

The current implementation focuses on rectangular mounting plates with four through holes as a controlled use case for investigating agentic CAD development.

Rather than relying on the LLM to generate geometry directly, the system delegates geometric operations to dedicated CAD tools and independently verifies the resulting model.

## 2. Key Features

- Natural language-driven CAD generation
- Autonomous tool selection through LLM tool calling
- Multi-turn interaction and persistent session state
- Deterministic metric unit normalization
- Parametric CAD model modification
- SolidCraft CLI and MCP integration
- Engineering constraint enforcement
- Ten geometric validation checks
- Preservation of the previous model after rejected modifications
- Tool-call error feedback and recovery
- LLM connection retry mechanism
- Tool result caching
- Structured execution history

## 3. System Architectur

```mermaid
flowchart TD
    A[User Natural Language Request] --> B[Unit Normalization]
    B --> C[LLM Agent]
    C --> D[Tool Dispatcher]

    D --> E[CAD Generation]
    D --> F[Model Inspection]
    D --> G[Parametric Modification]
    D --> H[Volume Calculation]
    D --> I[Geometric Validation]

    E --> J[SolidCraft CLI]
    F --> J
    G --> K[SolidCraft MCP Server]
    I --> J
    I --> K

    J --> L[CAD Model and Geometry Data]
    K --> L

    L --> M[Deterministic Validation]
    H --> N[Tool Feedback]
    M --> N

    N --> C
    C --> O[Final Response]
```

The system separates reasoning, execution and verification into distinct components.

| Component | Responsibility |
|---|---|
| LLM | Interpret user requirements and select appropriate tools |
| Agentic loop | Manage interaction, tool execution and feedback |
| CAD generator | Translate structured requirements into CAD commands |
| SolidCraft CLI | Generate and inspect CAD models |
| SolidCraft MCP server | Modify model parameters and inspect topology |
| Validator | Independently verify geometric requirements |
| Session state | Maintain the current model and design requirements |

This separation reduces reliance on the LLM for numerical calculations and geometric correctness.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| Qwen3 4B | Local language model |
| Ollama | Local LLM inference |
| SolidCraft CLI | CAD generation and evaluation |
| Model Context Protocol | Communication with the SolidCraft MCP server |
| JSON | Structured CAD commands and tool feedback |
| Git | Version control |

## 5. Available Agent Tools

The LLM interacts with a controlled set of high-level tools rather than receiving unrestricted access to the CAD environment.

| Tool | Description |
|---|---|
| `generate_plate` | Generate a parametric mounting plate |
| `inspect_model` | Retrieve geometric and model information |
| `validate_design` | Verify the model against design requirements |
| `modify_plate` | Modify the length or width of an existing model |
| `calculate_volume` | Calculate theoretical plate volume |

## 6. Parametric CAD Design

The supported mounting plate consists of four CAD features:

1. Fully constrained rectangular sketch
2. Extrusion
3. Through-hole feature
4. Rectangular hole pattern

The design supports configurable length, width, thickness and hole diameter, with four holes positioned at fixed offsets from the plate boundaries.

Parametric expressions maintain dependencies between the plate dimensions and hole pattern spacing.

For example:

```text
Horizontal pattern spacing = d2 - 20 mm
Vertical pattern spacing   = d1 - 20 mm
```

Here, `d2` represents the plate length and `d1` represents its width.

This allows the hole pattern to adapt when the plate dimensions change, preserving the intended geometry.

## 7. Geometric Validation

The generated and modified CAD models are evaluated using ten deterministic checks.

| Check | Description |
|---|---|
| Geometry | Verify the presence of a single closed body |
| Dimensions | Compare bounding box dimensions with requirements |
| Volume | Compare measured and theoretical volume |
| Sketches | Check sketch constraints and validity |
| Timeline | Detect feature execution errors |
| Holes | Verify the expected number of cylindrical hole surfaces |
| Symmetry | Check the center of mass against the expected center |
| Hole positions | Verify cylindrical hole coordinates |
| Hole diameters | Verify hole diameters |
| Hole depths | Verify cylindrical surface extents through the plate |

The expected volume is calculated as:

```text
V = L × W × T - n × π × (d / 2)² × T
```

Where:

- L = plate length
- W = plate width
- T = plate thickness
- n = number of holes
- d = hole diameter

Dimensional and topology checks use numerical tolerances rather than exact floating-point equality.

These checks verify the implemented geometric requirements. They do not establish structural integrity or manufacturing feasibility.

## 8. Project Structure

```text
agentic-cad-assistant/
├── examples/
│   ├── mounting_plate.json
│   ├── mounting_plate.sc
│   └── mounting_plate.step
├── src/
│   ├── agent.py
│   ├── agentic_loop.py
│   ├── cad_generator.py
│   ├── cad_modifier.py
│   ├── cad_tools.py
│   ├── llm_client.py
│   ├── mcp_client.py
│   ├── solidcraft_client.py
│   ├── topology_validator.py
│   ├── unit_converter.py
│   └── validator.py
├── tests/
│   ├── fixtures/
│   ├── fixture_utils.py
│   └── test_*.py
├── main.py
├── main_agentic.py
├── requirements.txt
├── README.md
└── .gitignore
```

Generated CAD models and experiment outputs are stored locally in the `outputs/` directory.

## 9. Installation and Setup

### Prerequisites

- Python 3.12
- Git
- SolidCraft CLI
- Ollama
- Qwen3 4B model

The prototype was developed and tested on Windows 11.

Install SolidCraft and ensure that `solidcraft-cli` is available in your system PATH.

Official resources:

- SolidCraft: https://solidcraft.io/
- Ollama: https://ollama.com/
- MCP: https://modelcontextprotocol.io/

### Python Environment

From the project root directory:

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

Install Python dependencies:

```powershell
pip install -r requirements.txt
```

### Local LLM Setup

Download the language model:

```powershell
ollama pull qwen3:4b
```

Ensure that the Ollama service is running.

The application communicates with the local Ollama API.

### Run the Agent

```powershell
python main_agentic.py
```

Use `reset` to start a new CAD session or `exit` to close the application.

## 10. Usage Examples

### Generate a CAD Model

```text
Create a mounting plate that is 150 mm long, 90 mm wide
and 6 mm thick, with four 12 mm through holes.
```

The agent extracts the design requirements, selects the generation tool and validates the resulting CAD model.

Example result:

```text
CAD model successfully generated and geometrically validated.

Length: 150 mm
Width: 90 mm
Thickness: 6 mm
Holes: 4
Hole diameter: 12 mm
Validation: 10/10 checks passed.
```

### Modify an Existing Model

```text
Increase the length to 200 mm.
```

The agent modifies the existing model through SolidCraft MCP while preserving the remaining requirements.

### Inspect the Model

```text
Inspect the current model and validate it again.
```

The inspection tool retrieves model dimensions, volume, sketch information and feature history. Detailed topology is retrieved through MCP for validation. The validation tool evaluates these properties against the design requirements.

### Invalid Design Request

```text
Change the width to 25 mm.
```

For a plate with 12 mm diameter holes, this request violates the conservative dimension constraint implemented in the prototype.

Example result:

```text
Design operation failed: width must be greater than 32.0 mm.
The requested change was not successfully completed.
```

The previous valid model is preserved.

### Unit Normalization

```text
Create a plate that is 15 cm long, 8 cm wide and
0.5 cm thick, with four holes of 0.8 cm diameter.
```

Explicit metric units are normalized to millimeters before the request is processed by the LLM.

## 11. Testing and Results

The project includes unit tests, CAD integration test scripts and interactive end-to-end experiments.

### Unit Tests

```powershell
python -m tests.test_units
python -m tests.test_topology_validator
```

### CAD Integration Tests

```powershell
python -m tests.test_mcp_inspect
python -m tests.test_mcp_modify
python -m tests.test_modifier
python -m tests.test_mcp_topology
```

Test fixtures provide fixed reference CAD models and topology reports. Each CAD integration test uses an isolated working copy to preserve the original fixture.

### Observed Results

| Scenario                               | Observed Result               |
| -------------------------------------- | ----------------------------- |
| Unit normalization                     | 13 test cases passed          |
| Topology validation                    | 7 test cases passed           |
| CAD generation                         | 10/10 geometric checks passed |
| Length modification                    | Successful                    |
| Width modification                     | Successful                    |
| Parametric dependency preservation     | Successful                    |
| Invalid modification rejection         | Successful                    |
| Previous model preservation            | Successful                    |
| MCP inspection and topology extraction | Successful                    |

### Example CAD Models

| Length |  Width | Thickness | Hole Diameter | Measured Volume |
| -----: | -----: | --------: | ------------: | --------------: |
| 150 mm |  90 mm |      6 mm |         12 mm |   78,285.66 mm³ |
| 200 mm |  90 mm |      6 mm |         12 mm |  105,285.66 mm³ |
| 200 mm | 120 mm |      6 mm |         12 mm |  141,285.66 mm³ |

These results demonstrate the feasibility of the proposed approach within the supported design scope. They are proof-of-concept experiments rather than a comprehensive performance benchmark.

## 12. Engineering Challenges

### LLM Reliability

Language models may generate incorrect tool arguments, unnecessary tool calls or inaccurate explanations.

The implementation uses structured tool definitions, argument validation, error feedback and deterministic calculations to reduce these risks.

### Parametric Dependencies

Changing a CAD dimension can unintentionally invalidate dependent geometric features. In an early experiment, increasing the plate length from 150 mm to 200 mm left the hole pattern spacing unchanged, making the hole arrangement asymmetric even though dimensions, volume and hole count could still pass validation.

Replacing fixed pattern spacing with `d2 - 20 mm` and `d1 - 20 mm` preserved the 10 mm hole-center offsets. Center-of-mass and explicit hole topology checks were added to detect such inconsistencies.

### Geometric Correctness

A successfully generated CAD file does not necessarily satisfy all design requirements.

Independent validation is therefore required to verify dimensions, volume, topology and other geometric properties.

### State Management

Invalid modifications should not overwrite the previous valid CAD model.

The modification workflow validates the updated geometry before accepting and saving the result.

### Computational Efficiency

Local LLM inference can introduce latency, particularly as the conversation history grows.

Compact tool feedback, bounded agent steps, result caching and connection retries are used to mitigate some of these issues.

## 13. Current Limitations

- The prototype supports a predefined mounting plate design rather than arbitrary CAD geometry.
- Only length and width modifications are currently supported.
- Hole count and boundary offsets are fixed.
- LLM tool selection is not guaranteed to be correct.
- Explicitly requested tool operations may occasionally be omitted by the LLM.
- Local inference can experience timeouts and inconsistent response formatting.
- Autonomous geometric repair is not implemented.
- Full transactional handling of model generation remains an area for improvement.
- Structural analysis, material suitability and manufacturing constraints are not evaluated.

## 14. Future Work

Potential extensions include:

- Generalization to additional CAD part families
- Dynamic feature planning and feature tree generation
- Autonomous geometric error correction
- Constraint-based optimization
- Retrieval-augmented generation using CAD documentation
- Integration with structural analysis and simulation tools
- Human-in-the-loop approval for critical design changes
- Improved context management and tool selection reliability
- Evaluation across larger and more complex CAD tasks

## 15. Conclusion

This project demonstrates how language models can be combined with traditional CAD systems to support agentic engineering workflows.

The central design principle is to use the LLM for interpreting intent and coordinating actions, while delegating geometric execution and verification to specialized, deterministic tools.

The prototype provides a foundation for exploring more general, reliable and engineering-aware CAD agents.
