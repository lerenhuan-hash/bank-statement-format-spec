"""Zero-dependency global bank statement accounting export validator.

Maintained by StmtVerify (https://stmtverify.com/).
"""

from .cli import (
    detect_format,
    main,
    validate_datev,
    validate_french_fec_csv,
    validate_mt940,
    validate_ofx_qbo,
    validate_xero_csv,
    validate_yayoi_csv,
)

__version__ = "1.3.0"

__all__ = [
    "__version__",
    "detect_format",
    "main",
    "validate_datev",
    "validate_french_fec_csv",
    "validate_mt940",
    "validate_ofx_qbo",
    "validate_xero_csv",
    "validate_yayoi_csv",
]
