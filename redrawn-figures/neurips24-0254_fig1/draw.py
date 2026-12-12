"""Dựng lại hình neurips24-0254_fig1 dưới dạng SVG có thể chỉnh sửa.

Automatically Learning Hybrid Digital Twins of Dynamical Systems

Chỉnh sửa nhanh:
  * CANVAS  — kích thước trang và viewBox (đơn vị pt như bản PDF gốc).
  * PALETTE — toàn bộ màu tô / màu nét; đổi một mã màu sẽ đổi mọi phần tử dùng nó.
  * FONTS   — họ font của các khối chữ.
  * LABELS  — nội dung từng dòng chữ theo thứ tự đọc. Khi đổi độ dài một nhãn,
              vị trí từng ký tự được bỏ và chữ được đặt từ điểm đầu dòng.
  * build() — các khối, đường nối, ký hiệu và chữ theo đúng thứ tự chồng lớp.
              Hình học giữ nguyên toạ độ, transform và vùng cắt (clipPath) của hình gốc.
  * assets/ — chỉ những vùng hình gốc vốn là ảnh raster (ảnh chụp, render, heatmap...).

Chạy:  python3 draw.py   ->  fig.svg, fig.pdf, fig.png
        Renderer ưu tiên: Chrome/Chromium qua playwright (khớp bản in nhất), sau đó rsvg-convert,
        cairosvg, pymupdf. Bản giao kèm theo được render bằng Chrome.
"""
from pathlib import Path
import base64
import re
import xml.etree.ElementTree as ET

OUT = Path(__file__).resolve().parent
PNG_DPI = 300

CANVAS = {
    'width': '396',
    'height': '139.20001',
    'viewBox': '0 0 396 139.20001',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#f2f2f2',
    'c03': '#ffd966',
    'c04': '#2b4719',
    'c05': '#fdf4a4',
    'c06': '#fbe5d6',
    'c07': '#a9d18e',
    'c08': '#b4c7e7',
    'c09': '#d0cece',
    'c10': '#bfbfbf',
    'c11': '#f8cbad',
    'c12': '#172c51',
}
P = PALETTE

FONTS = {
    'f01': "CMUSerif-Roman, CMUSerif, 'CMU Serif', 'Latin Modern Roman', 'LM Roman 10', 'Computer Modern', serif",  # PDF gốc: AAAAAB+CMUSerif-Roman, sans-serif
    'f02': "CMUSerif-Roman, CMUSerif, 'CMU Serif', 'Latin Modern Roman', 'LM Roman 10', 'Computer Modern', serif",  # PDF gốc: AAAAAC+CMUSerif-Roman, sans-serif
    'f03': "CMUSerif-Roman, CMUSerif, 'CMU Serif', 'Latin Modern Roman', 'LM Roman 10', 'Computer Modern', serif",  # PDF gốc: AAAAAD+CMUSerif-Roman, sans-serif
    'f04': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAF+CambriaMath, sans-serif
    'f05': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAAAG+Courier, 'Courier New', Courier, monospace
    'f06': "'Computer Modern', 'CMU Serif', 'Latin Modern Roman', 'LM Roman 10', serif",  # PDF gốc: Computer Modern, sans-serif
    'f07': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAAAJ+Courier, 'Courier New', Courier, monospace
    'f08': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAAAP+Courier, 'Courier New', Courier, monospace
    'f09': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAABD+Courier, 'Courier New', Courier, monospace
    'f10': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAABG+Courier, 'Courier New', Courier, monospace
    'f11': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAABW+Courier, 'Courier New', Courier, monospace
    'f12': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAACJ+Courier, 'Courier New', Courier, monospace
    'f13': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAACR+Courier, 'Courier New', Courier, monospace
    'f14': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAADD+Courier, 'Courier New', Courier, monospace
    'f15': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAADP+Courier, 'Courier New', Courier, monospace
    'f16': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAAEF+Courier, 'Courier New', Courier, monospace
    'f17': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAAEI+Courier, 'Courier New', Courier, monospace
    'f18': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAAER+Courier, 'Courier New', Courier, monospace
    'f19': "Courier, 'Courier New', 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAAEW+Courier, 'Courier New', Courier, monospace
}
F = FONTS

LABELS = {
    't0001': 'Modeling ',
    't0002': 'Context',
    't0003': 'Evaluation ',
    't0004': 'Feedback',
    't0005': 'Modeling ',
    't0006': 'Agent',
    't0007': 'HDTwin',
    't0008': 'Compute component',
    't0009': '-',
    't0010': 'wise ',
    't0011': 'val',
    't0012': 'loss',
    't0013': 'Set of Top',
    't0014': '-',
    't0015': '𝐾',
    't0016': 'HDTwins',
    't0017': 'Compute average ',
    't0018': 'val',
    't0019': 'loss',
    't0020': 'Update ',
    't0021': 'population',
    't0022': '3',
    't0023': ') Evaluate ',
    't0024': 'HDTwin',
    't0025': 'Modeling ',
    't0026': 'Context',
    't0027': '<latexit sha1_base64="BbTNiL1tf7iDA4UaJcxY/rWa5/w=">AAAB/nicbVDLSsNAFJ3UV42vqLhyEyyCq5KIqBux6MZlRfuANpbJdNoOnUzCzI1YQsBfEcGFIm79A/duxL9x0nahrQcGDufcyz1z/IgzBY7zbeRmZufmF/KL5tLyyuqatb5RVWEsCa2QkIey7mNFORO0Agw4rUeS4sDntOb3zzO/dkulYqG4hkFEvQB3BeswgkFLLWurGWDoEcyTq/QmIaEAegdpyyo4RWcIe5q4Y1I4/TBPoscvs9yyPpvtkMQBFUA4VqrhOhF4CZbACKep2YwVjTDp4y5taCpwQJWXDOOn9q5W2nYnlPoJsIfq740EB0oNAl9PZmHVpJeJ/3mNGDrHXsJEFAMVZHSoE3MbQjvrwm4zSQnwgSaYSKaz2qSHJSagGzN1Ce7kl6dJdb/oHhYPLp1C6QyNkEfbaAftIRcdoRK6QGVUQQQl6AE9oxfj3ngyXo230WjOGO9soj8w3n8AsxGZnw==</latexit>',
    't0028': '𝒮',
    't0029': 'context',
    't0030': '<latexit sha1_base64="BbTNiL1tf7iDA4UaJcxY/rWa5/w=">AAAB/nicbVDLSsNAFJ3UV42vqLhyEyyCq5KIqBux6MZlRfuANpbJdNoOnUzCzI1YQsBfEcGFIm79A/duxL9x0nahrQcGDufcyz1z/IgzBY7zbeRmZufmF/KL5tLyyuqatb5RVWEsCa2QkIey7mNFORO0Agw4rUeS4sDntOb3zzO/dkulYqG4hkFEvQB3BeswgkFLLWurGWDoEcyTq/QmIaEAegdpyyo4RWcIe5q4Y1I4/TBPoscvs9yyPpvtkMQBFUA4VqrhOhF4CZbACKep2YwVjTDp4y5taCpwQJWXDOOn9q5W2nYnlPoJsIfq740EB0oNAl9PZmHVpJeJ/3mNGDrHXsJEFAMVZHSoE3MbQjvrwm4zSQnwgSaYSKaz2qSHJSagGzN1Ce7kl6dJdb/oHhYPLp1C6QyNkEfbaAftIRcdoRK6QGVUQQQl6AE9oxfj3ngyXo230WjOGO9soj8w3n8AsxGZnw==</latexit>',
    't0031': '𝒮',
    't0032': 'context',
    't0033': '<latexit sha1_base64="qOe0U2anFLD6QFOCdyu2jrW1Bdw=">AAAB8HicbVBNSwMxEJ31s9avqkcvwSLUg2VXinoseumxgv2Qdi3ZNNuGJtklyQpl6a/w4kERr/4cb/4b03YP2vpg4PHeDDPzgpgzbVz321lZXVvf2Mxt5bd3dvf2CweHTR0litAGiXik2gHWlDNJG4YZTtuxolgEnLaC0e3Ubz1RpVkk7804pr7AA8lCRrCx0kPtMS0Nzr2zSa9QdMvuDGiZeBkpQoZ6r/DV7UckEVQawrHWHc+NjZ9iZRjhdJLvJprGmIzwgHYslVhQ7aezgyfo1Cp9FEbKljRopv6eSLHQeiwC2ymwGepFbyr+53USE177KZNxYqgk80VhwpGJ0PR71GeKEsPHlmCimL0VkSFWmBibUd6G4C2+vEyaF2Xvsly5qxSrN1kcOTiGEyiBB1dQhRrUoQEEBDzDK7w5ynlx3p2PeeuKk80cwR84nz9+5I+R</latexit>',
    't0034': 'ℋ',
    't0035': '(',
    't0036': 'g',
    't0037': '−',
    't0038': '1)',
    't0039': '<latexit sha1_base64="PDKOIt/dH3jREfmI2cRPr76tA8E=">AAACl3icjVFda9swFJW9rzb7yra+jL2IhZVktMEeZRuDsrKOUehLCktbiNIgy9eJqCwZ6XoQjP9Sf8ze9m8mx3nY0j3sguCccz8knZsUSjqMol9BeOfuvfsPtrY7Dx89fvK0++z5uTOlFTAWRhl7mXAHSmoYo0QFl4UFnicKLpLr4yZ/8QOsk0Z/x2UB05zPtcyk4OilWfeG5RwXgqtqVF9V/fl+PKjpIWXVbj/z3LNZxXAByPcoMznMeb+lg6u3tZdSUMjbQs/KwklldMsHe4x1dplKDboGrQae/u/A042Bng9YPev2omG0CnobxGvQI+sYzbo/WWpEmYNGobhzkzgqcFpxi1IoqDusdFBwcc3nMPFQ8xzctFr5WtM3XklpZqw/GulK/bOj4rlzyzzxlY2LbjPXiP/KTUrMPk4rqYsSQYv2oqxUFA1tlkRTaUGgWnrAhZX+rVQsuOUC/So73oR488u3wfm7Yfx+eHB20Dv6srZji7wir0mfxOQDOSInZETGRAQ7wafgOPgavgw/h9/Ck7Y0DNY9L8hfEZ79BvCXxWI=</latexit>',
    't0040': '𝒫',
    't0041': '(',
    't0042': 'g',
    't0043': '−',
    't0044': '1)',
    't0045': '=',
    't0046': '{',
    't0047': '(',
    't0048': 'f',
    't0049': '(1)',
    't0050': 'θ',
    't0051': ',',
    't0052': 'ω',
    't0053': '(',
    't0054': 'θ',
    't0055': ')',
    't0056': '∗',
    't0057': ',',
    't0058': 'δ',
    't0059': '(1)',
    't0060': ',',
    't0061': 'υ',
    't0062': '(1)',
    't0063': ')',
    't0064': ',',
    't0065': '...',
    't0066': '(',
    't0067': 'f',
    't0068': '(',
    't0069': 'K',
    't0070': ')',
    't0071': 'θ',
    't0072': ',',
    't0073': 'ω',
    't0074': '(',
    't0075': 'θ',
    't0076': ')',
    't0077': '∗',
    't0078': ',',
    't0079': 'δ',
    't0080': '(',
    't0081': 'K',
    't0082': ')',
    't0083': ',',
    't0084': 'υ',
    't0085': '(',
    't0086': 'K',
    't0087': ')',
    't0088': ')',
    't0089': '}',
    't0090': '2) Optimize ',
    't0091': 'model ',
    't0092': 'parameterization',
    't0093': '<latexit sha1_base64="iCvsSaBgp4eRNfuwmpgsCn+d5aA=">AAACBnicbVA9SwNBEN2LXzF+RS1FOAyCVbiToJZBG4sIEcwHJCHsbSbJkt27Y3dODMdVNv4VGwtFbP0Ndv4bN8kVmvhg4O17M+zM80LBNTrOt5VZWl5ZXcuu5zY2t7Z38rt7dR1EikGNBSJQTY9qENyHGnIU0AwVUOkJaHijq4nfuAeleeDf4TiEjqQDn/c5o2ikbv6wjfCAiHGlcpN04+lLyVgGPRBJ0s0XnKIzhb1I3JQUSIpqN//V7gUskuAjE1TrluuE2ImpQs4EJLl2pCGkbEQH0DLUpxJ0J56ekdjHRunZ/UCZ8tGeqr8nYiq1HkvPdEqKQz3vTcT/vFaE/YtOzP0wQvDZ7KN+JGwM7Ekmdo8rYCjGhlCmuNnVZkOqKEOTXM6E4M6fvEjqp0X3rFi6LRXKl2kcWXJAjsgJcck5KZNrUiU1wsgjeSav5M16sl6sd+tj1pqx0pl98gfW5w/9AJoc</latexit>',
    't0094': 'LLM',
    't0095': 'model',
    't0096': '<latexit sha1_base64="eYN6Y2OoZqGOUt85WjeMhhqtBik=">AAACgnicbVFNj9MwEHXCAkv5KnDkYlGt1K5QSWAFHDisgAMHJBaJ7q5Ul2riTlprbSeyJ0AV5Yfwt7jxa8BpI7QfjGTp6c2beeOZrNTKU5L8juJrO9dv3Ny91bt95+69+/0HD499UTmJE1nowp1m4FErixNSpPG0dAgm03iSnb1r8yff0HlV2C+0LnFmYGlVriRQoOb9n6IwuIRhLWiFBM3o677QmBM4V3zngvAHOVODWxplm3ndqbfiERfKcvHpPNVwYYBWEnT9sRnm867vU36xsgmE6P2Tvm9bd17kIFg1o3l/kIyTTfCrIO3AgHVxNO//EotCVgYtSQ3eT9OkpFmYnZTU2PRE5bEEeQZLnAZowaCf1ZsVNnwvMAueFy48S3zDnq+owXi/NllQtkP7y7mW/F9uWlH+elYrW1aEVm6N8kpzKnh7D75QDiXpdQAgnQqzcrkCB5LC1XphCenlL18Fx8/H6cvxweeDweHbbh277DF7woYsZa/YIfvAjtiESfYn2ovG0bN4J96P0/jFVhpHXc0jdiHiN38B6FnEmw==</latexit>',
    't0097': 'ω',
    't0098': '(',
    't0099': 'θ',
    't0100': ')',
    't0101': '∗',
    't0102': '←',
    't0103': 'argmin',
    't0104': 'ω',
    't0105': '(',
    't0106': 'θ',
    't0107': ')',
    't0108': '∈',
    't0109': 'Ω',
    't0110': '(',
    't0111': 'θ',
    't0112': ')',
    't0113': 'ℒ',
    't0114': '(',
    't0115': 'f',
    't0116': 'θ',
    't0117': ',',
    't0118': 'ω',
    't0119': '(',
    't0120': 'θ',
    't0121': ')',
    't0122': ',',
    't0123': '𝒟',
    't0124': 'train',
    't0125': ')',
    't0126': '<latexit sha1_base64="HXg0t7nFwB4JIYF3xxhtNXs/feI=">AAACcHicbVFNbxMxEPUuX234SumlEiAMEVJSQbRbVdBjBZceihQEaStlQ+R1ZhOr9nplzyIiy+f+P278CC78ArxJKkHbkSy9eW9mPH7OKyksJsmvKL51+87dexubrfsPHj563N56cmJ1bTgMuZbanOXMghQlDFGghLPKAFO5hNP8/GOjn34HY4Uuv+KigrFis1IUgjMM1KR9UUxchnNA9oZmWsGMdVdpz9PMCkUzhB+I6I6PP/mmNGRGOaWnIL3vZorhnDPpjvw31529TXs+zLkkBzeRXwJ5OYbrskHe9ybtTtJPlkGvg3QNOmQdg0n7ZzbVvFZQIpfM2lGaVDh2zKDgEnwrqy1UjJ+zGYwCLJkCO3ZLwzx9HZgpLbQJp0S6ZP/tcExZu1B5qGzWtle1hrxJG9VYHIydKKsaoeSri4paUtS0cZ9OhQGOchEA40aEXSmfM8M4hj9qBRPSq0++Dk72+um7/v7n/c7hh7UdG+QpeUW6JCXvySE5IgMyJJz8jrajZ9Hz6E+8E7+IX65K42jds03+i3j3L4+wvlg=</latexit>',
    't0127': 'f',
    't0128': 'θ',
    't0129': ',',
    't0130': 'ω',
    't0131': '(',
    't0132': 'θ',
    't0133': ')',
    't0134': '∼',
    't0135': 'LLM',
    't0136': 'model',
    't0137': '(',
    't0138': 'ℋ',
    't0139': '(',
    't0140': 'g',
    't0141': '−',
    't0142': '1)',
    't0143': ',',
    't0144': '𝒫',
    't0145': '(',
    't0146': 'g',
    't0147': '−',
    't0148': '1)',
    't0149': ',',
    't0150': '𝒮',
    't0151': 'context',
    't0152': ')',
    't0153': '<latexit sha1_base64="4PWfXA1kYScT4qAWyohmA//9Qrg=">AAACBXicbVDJSgNBEO1xjXEb9aiHxiBEkTAjQT0GvXiMYBZIYujp1CRNeha6a4Qw5OLFX/HiQRGv/oM3/8bOctDEBwWv36uiq54XS6HRcb6thcWl5ZXVzFp2fWNza9ve2a3qKFEcKjySkap7TIMUIVRQoIR6rIAFnoSa178e+bUHUFpE4R0OYmgFrBsKX3CGRmrbB347bWIPkJ3SZhRAl+Unz+P7k2HbzjkFZww6T9wpyZEpym37q9mJeBJAiFwyrRuuE2MrZQoFlzDMNhMNMeN91oWGoSELQLfS8RVDemSUDvUjZSpEOlZ/T6Qs0HoQeKYzYNjTs95I/M9rJOhftlIRxglCyCcf+YmkGNFRJLQjFHCUA0MYV8LsSnmPKcbRBJc1IbizJ8+T6lnBPS8Ub4u50tU0jgzZJ4ckT1xyQUrkhpRJhXDySJ7JK3mznqwX6936mLQuWNOZPfIH1ucPiv6X9w==</latexit>',
    't0154': 'f',
    't0155': 'θ',
    't0156': ',',
    't0157': 'ω',
    't0158': '(',
    't0159': 'θ',
    't0160': ')',
    't0161': '∗',
    't0162': '<latexit sha1_base64="kYeK8W+oXhNwSMSB4jlCjHQXI4U=">AAACOXicbVBNaxRBEO1J/IgbPzZ69NK4CBsJy4wEk4sQ1IMHDyu4SWBns9T01uw26Y+huyZkGeZv5eK/8CZ48aBIrvkD9uwuqIkPGl6/ekVVvaxQ0lMcf43W1m/dvnN3415r8/6Dh4/aW48PvS2dwIGwyrrjDDwqaXBAkhQeFw5BZwqPstO3Tf3oDJ2X1nyieYEjDVMjcymAgjRu99Oy8FJZw1/zVAPNBKjqQ93Nx1VKMyTY4anVOIXu8rt98qLe+eN8Vzc+PCenqzNQdb09bnfiXrwAv0mSFemwFfrj9pd0YkWp0ZBQ4P0wiQsaVeBICoV1Ky09FiBOYYrDQA1o9KNqcXnNnwdlwnPrwjPEF+rfHRVo7+c6C85mZX+91oj/qw1LyvdHlTRFSWjEclBeKk6WNzHyiXQoSM0DAeFk2JWLGTgQFMJuhRCS6yffJIcve8mr3u7H3c7Bm1UcG+wpe8a6LGF77IC9Z302YIJdsG/sB/sZfY6+R7+iy6V1LVr1PGH/ILr6DXk9rf0=</latexit>',
    't0163': 'υ',
    't0164': '=',
    't0165': 'ℒ',
    't0166': '(',
    't0167': 'f',
    't0168': 'θ',
    't0169': ',',
    't0170': 'ω',
    't0171': '(',
    't0172': 'θ',
    't0173': ')',
    't0174': '∗',
    't0175': ',',
    't0176': '𝒟',
    't0177': 'val',
    't0178': ')',
    't0179': 'User',
    't0180': '<latexit sha1_base64="I0pB0qwxgVuUsYUPjGBMll/5dbo=">AAACMnicbVDBShxBEO1RE3WjyWqOXhqXwBpkmQmiXgQxHvRmwFVhZ11qemt2G7tnhu4acRnmm7z4JYEczCEiXv2I9OzuwWgeNLx+r4qqelGmpCXfv/dmZufevZ9fWKx9WFr++Km+snpm09wIbItUpeYiAotKJtgmSQovMoOgI4Xn0dX3yj+/RmNlmpzSKMOuhkEiYymAnNSrH4d9VAR8j09IM+4VIQ2RYJOHqcYBNCffjcuvpZM00FCAKg7Lqg5vyOjiGlRZbvTqDb/lj8HfkmBKGmyKk179Z9hPRa4xIaHA2k7gZ9QtwJAUCstamFvMQFzBADuOJqDRdovxySX/4pQ+j1PjXkJ8rL7sKEBbO9KRq6xWtq+9Svyf18kp3u0WMslywkRMBsW54pTyKj/elwYFqZEjIIx0u3IxBAOCXMo1F0Lw+uS35OxbK9hubf3YauwfTONYYGtsnTVZwHbYPjtiJ6zNBLtlv9gf9uDdeb+9R+9pUjrjTXs+s3/gPf8F4kKqow==</latexit>',
    't0181': 'δ',
    't0182': '=',
    't0183': 'δ',
    't0184': '(',
    't0185': 'f',
    't0186': 'θ',
    't0187': ',',
    't0188': 'ω',
    't0189': '(',
    't0190': 'θ',
    't0191': ')',
    't0192': '∗',
    't0193': ',',
    't0194': '𝒟',
    't0195': 'val',
    't0196': ')',
    't0197': '1) ',
    't0198': 'Modeling agent generates ',
    't0199': 'specification',
    't0200': 'Modeling ',
    't0201': 'Context',
    't0202': '<latexit sha1_base64="KrpJOoLwjee/kOJZDXkTWAbH6I0=">AAACV3icbVFNaxsxENVuvhz3I0577EXEJNihNbshtD2G9tKjC3US8DpmVp61RbTSIs22mGX/ZOklf6WXVmv7kDp9IHh6b4bRPKWFko6i6CEId3b39g9ah+1nz1+8POocv7p2prQCR8IoY29TcKikxhFJUnhbWIQ8VXiT3n9u/JvvaJ00+hstC5zkMNcykwLIS9OOTnKghQBVDeu7qjfv1zxRmBFYa37wsy33Xdz4plCl40nSPuO9bFoltECCt17PcQ699bV/d157aYZqZZWFk8ro/rTTjQbRCvwpiTekyzYYTjs/k5kRZY6ahALnxnFU0KQCS1IorNtJ6bAAcQ9zHHuqIUc3qVa51PzUKzOeGeuPJr5SH3dUkDu3zFNf2ezptr1G/J83Lin7OKmkLkpCLdaDslJxMrwJmc+kRUFq6QkIK/1buViABUH+K9o+hHh75afk+mIQvx9cfr3sXn3axNFib9gJ67GYfWBX7AsbshET7Bf7HewEu8FD8CfcD1vr0jDY9Lxm/yA8/gsz/7LK</latexit>',
    't0203': '𝒫',
    't0204': '(',
    't0205': 'g',
    't0206': ')',
    't0207': '←',
    't0208': '𝒫',
    't0209': '(',
    't0210': 'g',
    't0211': '−',
    't0212': '1)',
    't0213': '⊕',
    't0214': '(',
    't0215': 'f',
    't0216': 'θ',
    't0217': ',',
    't0218': 'ω',
    't0219': '(',
    't0220': 'θ',
    't0221': ')',
    't0222': '∗',
    't0223': ',',
    't0224': 'δ',
    't0225': ',',
    't0226': 'υ',
    't0227': ')',
    't0228': '3) Evaluation agent generates ',
    't0229': 'NL feedback',
    't0230': 'Set of Top',
    't0231': '-',
    't0232': '𝐾',
    't0233': 'HDTwins',
    't0234': 'Evaluation ',
    't0235': 'Agent',
    't0236': '<latexit sha1_base64="ckF/kAhLyeGQ2wVo2WP31X7dhHk=">AAACBXicbVC7SgNBFJ31GeMraqnFYhCswq4EtQzaWESIYB6QLGF2cpMMmX0wczcYlm1s/BUbC0Vs/Qc7/8bJZgtNPHDhzDn3MvceNxRcoWV9G0vLK6tr67mN/ObW9s5uYW+/oYJIMqizQASy5VIFgvtQR44CWqEE6rkCmu7oeuo3xyAVD/x7nITgeHTg8z5nFLXULRx1EB4QMa5Wb5NunL6kF8OYiiTpFopWyUphLhI7I0WSodYtfHV6AYs88JEJqlTbtkJ0YiqRMwFJvhMpCCkb0QG0NfWpB8qJ0ysS80QrPbMfSF0+mqn6eyKmnlITz9WdHsWhmvem4n9eO8L+pRNzP4wQfDb7qB8JEwNzGonZ4xIYiokmlEmudzXZkErKUAeX1yHY8ycvksZZyT4vle/KxcpVFkeOHJJjckpsckEq5IbUSJ0w8kieySt5M56MF+Pd+Ji1LhnZzAH5A+PzByzkmak=</latexit>',
    't0237': 'LLM',
    't0238': 'eval',
    't0239': '<latexit sha1_base64="BbTNiL1tf7iDA4UaJcxY/rWa5/w=">AAAB/nicbVDLSsNAFJ3UV42vqLhyEyyCq5KIqBux6MZlRfuANpbJdNoOnUzCzI1YQsBfEcGFIm79A/duxL9x0nahrQcGDufcyz1z/IgzBY7zbeRmZufmF/KL5tLyyuqatb5RVWEsCa2QkIey7mNFORO0Agw4rUeS4sDntOb3zzO/dkulYqG4hkFEvQB3BeswgkFLLWurGWDoEcyTq/QmIaEAegdpyyo4RWcIe5q4Y1I4/TBPoscvs9yyPpvtkMQBFUA4VqrhOhF4CZbACKep2YwVjTDp4y5taCpwQJWXDOOn9q5W2nYnlPoJsIfq740EB0oNAl9PZmHVpJeJ/3mNGDrHXsJEFAMVZHSoE3MbQjvrwm4zSQnwgSaYSKaz2qSHJSagGzN1Ce7kl6dJdb/oHhYPLp1C6QyNkEfbaAftIRcdoRK6QGVUQQQl6AE9oxfj3ngyXo230WjOGO9soj8w3n8AsxGZnw==</latexit>',
    't0240': '𝒮',
    't0241': 'context',
    't0242': '<latexit sha1_base64="q58lENv0p46RnEHSMSjdLbGCwuY=">AAACQ3icbVBNTxsxEPVCaWlaaArHXqxGSEFC0S5CbY8ILhyolKoNILIh8jqTYGF7V/YsIrL837j0D/TGH+iFAwj1WqneJEJ89EmWnt+bGY9fVkhhMY6vorn5FwsvXy2+rr15u7T8rv5+5cDmpeHQ4bnMzVHGLEihoYMCJRwVBpjKJBxmZ7uVf3gOxopc/8BxAT3FRloMBWcYpH79eO/ENUfrPrVCpQgXiOj297/6vpvcjHJwzqT3zVQxPOVMuu/+5N7jua6Y9xv03m/76cT1fr0Rt+IJ6HOSzEiDzNDu13+lg5yXCjRyyaztJnGBPccMCi7B19LSQsH4GRtBN1DNFNiem2Tg6VpQBnSYm3A00on6sMMxZe1YZaGy2tQ+9Srxf163xOGXnhO6KBE0nz40LCXFnFaB0oEwwFGOA2HciLAr5afMMI4h9loIIXn65efkYLOVfGptfdtqbO/M4lgkH8hH0iQJ+Uy2yR5pkw7h5JL8JjfkNvoZXUd30Z9p6Vw061kljxD9/Qc/6rQN</latexit>',
    't0243': 'ℋ',
    't0244': '(',
    't0245': 'g',
    't0246': ')',
    't0247': '∼',
    't0248': 'LLM',
    't0249': 'eval',
    't0250': '(',
    't0251': '𝒮',
    't0252': 'context',
    't0253': ',',
    't0254': '𝒫',
    't0255': '(',
    't0256': 'g',
    't0257': ')',
    't0258': ')',
    't0259': '<latexit sha1_base64="fpWY79JSM2dj/rRZ/hCjj90ydl4=">AAACM3icbVBNSwMxEM36WevXqkcvwSJ4kLIrRb0IRT2IJwVrhW4ps2lqQ7PZJZktlmX/kxf/iAdBPCji1f9gWntQ64PAy3szzMwLEykMet6zMzU9Mzs3X1goLi4tr6y6a+vXJk414zUWy1jfhGC4FIrXUKDkN4nmEIWS18PeydCv97k2IlZXOEh4M4JbJTqCAVqp5Z4HEWCXgcxOc3pEg+zHv5UFyO9QRxlqECrPd+m/bh9kngd5yy15ZW8EOkn8MSmRMS5a7mPQjlkacYVMgjEN30uwmYFGwSTPi0FqeAKsB7e8YamCiJtmNro5p9tWadNOrO1TSEfqz44MImMGUWgrhzubv95Q/M9rpNg5bGZCJSlyxb4HdVJJMabDAGlbaM5QDiwBpoXdlbIuaGBoYy7aEPy/J0+S672yv1+uXFZK1eNxHAWySbbIDvHJAamSM3JBaoSRe/JEXsmb8+C8OO/Ox3fplDPu2SC/4Hx+AZzSrWY=</latexit>',
    't0260': '𝒟',
    't0261': '=',
    't0262': '{𝒟',
    't0263': 'train',
    't0264': ',',
    't0265': '𝒟',
    't0266': 'val',
    't0267': '}',
    't0268': '<latexit sha1_base64="hDy5NrqgLfRTUh9TctHghsElY8U=">AAAClnichVHda9swEJe9buuyj2bry2AvYmElHiXYo+zjYaW0jA76ksHSFqI0nGU5EZUlI50HwfhP2j/Tt/03k5Mw1nSwA8Hv4+4k3aWlkg7j+FcQ3tu6/+Dh9qPO4ydPn+10n784d6ayXIy4UcZepuCEklqMUKISl6UVUKRKXKTXJ61/8UNYJ43+jotSTAqYaZlLDuilafcnKwDnHFQ9bK7q/ixq6GfK6r1+Pq0ZzgXCPmWmEDPor2h09bZNTKLGG5lQCH9YVTqpjF7xaJ+xzh5TmUFHW/i/jme3Op5tdPQ8Ys2024sH8TLoXZCsQY+sYzjt3rDM8KoQGrkC58ZJXOKkBouSK9F0WOVECfwaZmLsoYZCuEm9HGtD33glo7mx/mikS/XvihoK5xZF6jPbIbpNrxX/5Y0rzD9OaqnLCoXmq4vySlE0tN0RzaQVHNXCA+BW+rdSPgcLHP0mO34IyeaX74Lzd4Pk/eDg20Hv6Hg9jm3yirwmfZKQD+SIfCVDMiI82A0+BcfBSfgyPAy/hKer1DBY1+ySWxEOfwNgl8Ua</latexit>',
    't0269': '𝒫',
    't0270': '(',
    't0271': 'g',
    't0272': ')',
    't0273': '=',
    't0274': '{',
    't0275': '(',
    't0276': 'f',
    't0277': '(1)',
    't0278': 'θ',
    't0279': ',',
    't0280': 'ω',
    't0281': '(',
    't0282': 'θ',
    't0283': ')',
    't0284': '∗',
    't0285': ',',
    't0286': 'δ',
    't0287': '(1)',
    't0288': ',',
    't0289': 'υ',
    't0290': '(1)',
    't0291': ')',
    't0292': ',',
    't0293': '...',
    't0294': '(',
    't0295': 'f',
    't0296': '(',
    't0297': 'K',
    't0298': ')',
    't0299': 'θ',
    't0300': ',',
    't0301': 'ω',
    't0302': '(',
    't0303': 'θ',
    't0304': ')',
    't0305': '∗',
    't0306': ',',
    't0307': 'δ',
    't0308': '(',
    't0309': 'K',
    't0310': ')',
    't0311': ',',
    't0312': 'υ',
    't0313': '(',
    't0314': 'K',
    't0315': ')',
    't0316': ')',
    't0317': '}',
}
L = LABELS

_MIME = {'png': 'png', 'jpg': 'jpeg', 'jpeg': 'jpeg', 'gif': 'gif', 'svg': 'svg+xml', 'webp': 'webp'}


def IMG(name):
    """Nhúng một ảnh raster từ assets/ (đúng các vùng ảnh của hình gốc)."""
    data = (OUT / 'assets' / name).read_bytes()
    return f'data:image/{_MIME[name.rsplit(".", 1)[1]]};base64,' + base64.b64encode(data).decode()


def E(parent, tag, attrs, text=None, pre=None):
    el = ET.SubElement(parent, tag, attrs)
    if text is not None:
        el.text = text
    if pre is not None:
        el.text = pre
    return el


def S(text_el, key, x, y, n, attrs=None, tail=None):
    """Một dòng chữ (tspan). x là vị trí từng ký tự; nếu nhãn đổi độ dài thì chỉ giữ điểm đầu."""
    msg = LABELS[key]
    if x is not None and len(msg) != n:
        x = x.split()[0] if x.split() else x
    a = dict(attrs or {})
    if x is not None:
        a['x'] = x
    if y is not None:
        a['y'] = y
    el = ET.SubElement(text_el, 'tspan', a)
    el.text = msg
    if tail:
        el.tail = tail
    return el


def build():
    root = ET.Element('svg', {**ROOT_ATTRS, **CANVAS})
    E(root, 'style', {})
    g1 = E(root, 'defs', {})
    g2 = E(g1, 'clipPath', {'id': 'clip_1'})
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-108.36,721.56)', 'd': 'M108.36 582.36H504.36V721.56H108.36Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M0 0H860V298H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M0 .1818174H859.8545V298.00004H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M216.2909 64.07276H273.6727V80H216.2909Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M216.2909 64.1587H273.6727V79.91397H216.2909Z'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M68.58181 231.8546H115.709049V244.94547H68.58181Z'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M68.58181 231.9252H115.709049V244.87473H68.58181Z'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M177.0182 215.7091H218.69097V229.89099H177.0182Z'})
    g10 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g10, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M243.3454 182.5454H394.7636V238.83634H243.3454Z'})
    g11 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g11, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M537.0182 180.5818H597.4546V193.67275H537.0182Z'})
    g12 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g12, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M662.4728 191.0546H821.09097V219.8546H662.4728Z'})
    g13 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g13, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M360.0728 267.2H600.0728V284.2182H360.0728Z'})
    g14 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g14, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M758.4728 142.4H801.4546V158.32724H758.4728Z'})
    g15 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g15, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M604.8728 72.8H708.5091V86.54543H604.8728Z'})
    g16 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g16, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M9.236376 244.9454H41.09094V212.8728H9.236376Z'})
    g17 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g17, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M8.945455 212.4727H41.236364V245.19997H8.945455Z'})
    g18 = E(g1, 'mask', {'id': 'mask_17'})
    g19 = E(g18, 'g', {'transform': 'matrix(.05672353,0,0,.057111924,5.8294899,25.744126)'})
    E(g19, 'image', {'id': 'image_18', 'width': '256', 'height': '256', 'xlink:href': IMG('img_4ed5e46d7f.png')})
    g20 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g20, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M605.5273 48.58181H709.3819V62.76362H605.5273Z'})
    g21 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g21, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M480.0728 19.78181H587.2V53.81819H480.0728Z'})
    g22 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g22, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M93.89094 37.67275H142.32724V50.76362H93.89094Z'})
    g23 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g23, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M413.309 208.2909H470.6909V224.21814H413.309Z'})
    g24 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g24, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M413.309 208.3769H470.6909V224.13217H413.309Z'})
    g25 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g25, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M263.4182 113.3818H446.4728V130.83637H263.4182Z'})
    g26 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g26, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M46.76362 213.3091H145.6V226.40004H46.76362Z'})
    g27 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g27, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M296.1454 38.32725H436.2182V94.40001H296.1454Z'})
    g28 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g28, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M296.1454 38.32725H436.2182V94.40001H296.1454Z'})
    g29 = E(root, 'g', {})
    g30 = E(g29, 'g', {'clip-path': 'url(#clip_1)'})
    g31 = E(g30, 'g', {'clip-path': 'url(#clip_2)'})
    g32 = E(g31, 'g', {'clip-path': 'url(#clip_3)'})
    E(g32, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M0 298H859.8545V.1818174H0Z', 'fill': P['c01']})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M60.18181 113.0541C60.18181 125.2247 70.04803 135.0909 82.21863 135.0909H446.3632C458.5338 135.0909 468.4 125.2247 468.4 113.0541V24.90964C468.4 12.73901 458.5338 2.872757 446.3632 2.872757H82.21863C70.04803 2.872757 60.18181 12.73901 60.18181 24.90964Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,29.053475,75.82243)', 'stroke-width': '57150', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 279868.4C0 125301.4 125301 0 279867.6 0H4904504C5059070 0 5184371 125301.4 5184371 279868.4V1399303C5184371 1553870 5059070 1679171 4904504 1679171H279867.6C125301 1679171 0 1553870 0 1399303Z'})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M150.9454 269.5266C150.9454 282.6413 161.5769 293.2728 174.6916 293.2728H590.6175C603.7321 293.2728 614.3636 282.6413 614.3636 269.5266V174.5461C614.3636 161.4315 603.7321 150.8 590.6175 150.8H174.6916C161.5769 150.8 150.9454 161.4315 150.9454 174.5461Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,70.42896,3.7136384)', 'stroke-width': '57150', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 301575.9C0 135020.1 135020.1 0 301575.8 0H5583835C5750391 0 5885411 135020.1 5885411 301575.9V1507828C5885411 1674384 5750391 1809404 5583835 1809404H301575.8C135020.1 1809404 0 1674384 0 1507828Z'})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M597.5636 108.0359C597.5636 117.0736 604.8901 124.4 613.9277 124.4H836.4723C845.5099 124.4 852.8364 117.0736 852.8364 108.0359V42.5823C852.8364 33.54465 845.5099 26.2182 836.4723 26.2182H613.9277C604.8901 26.2182 597.5636 33.54465 597.5636 42.5823Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,274.02433,80.695987)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 207824.1C0 93046.01 93045.94 0 207823.9 0H3034140C3148918 0 3241964 93046.01 3241964 207824.1V1039085C3241964 1153863 3148918 1246909 3034140 1246909H207823.9C93045.94 1246909 0 1153863 0 1039085Z'})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M404.4728 233.5997C404.4728 240.5285 410.0897 246.1454 417.0185 246.1454H467.1997C474.1285 246.1454 479.7454 240.5285 479.7454 233.5997V174.2547C479.7454 167.326 474.1285 161.7091 467.1997 161.7091H417.0185C410.0897 161.7091 404.4728 167.326 404.4728 174.2547Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,186.00196,25.197129)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 159330.3C0 71334.59 71334.6 0 159330.3 0H796632.7C884628.4 0 955963 71334.59 955963 159330.3V913011.7C955963 1001007 884628.4 1072342 796632.7 1072342H159330.3C71334.6 1072342 0 1001007 0 913011.7Z'})
    x33 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 32.844789 151.64437)', 'font-size': '55', 'font-family': F['f01']})
    S(x33, 't0001', x='0 50.418508 77.9185 108.284008 132.9185 148.39 163.8615 194.22699 221.72699', y='-1365', n=9)
    x34 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 34.242 158.20876)', 'font-size': '55', 'font-family': F['f01']})
    S(x34, 't0002', x='0 39.528505 67.0285 97.394008 118.59101 143.22551 172.447', y='-1365', n=7)
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M162.509 234.2906C162.509 240.8379 167.8166 246.1454 174.3638 246.1454H221.7816C228.3288 246.1454 233.6364 240.8379 233.6364 234.2906V173.5639C233.6364 167.0166 228.3288 161.7091 221.7816 161.7091H174.3638C167.8166 161.7091 162.509 167.0166 162.509 173.5639Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,75.70035,25.197129)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 150555.9C0 67406.19 67406.2 0 150556 0H752761C835910.8 0 903317 67406.19 903317 150555.9V921786.1C903317 1004936 835910.8 1072342 752761 1072342H150556C67406.2 1072342 0 1004936 0 921786.1Z'})
    x35 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 78.816928 185.56034)', 'font-size': '55', 'font-family': F['f01']})
    S(x35, 't0003', x='0 37.2405 66.456508 93.956508 109.42801 139.7935 167.2935 188.4905 203.96199 231.46199 261.8275', y='-1365', n=11)
    x36 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 80.5264 192.12471)', 'font-size': '55', 'font-family': F['f01']})
    S(x36, 't0004', x='0 36.091 60.725503 85.36001 115.72551 146.091 173.591 198.2255', y='-1365', n=8)
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M526.8728 226.5089C526.8728 232.7749 531.9524 237.8546 538.2184 237.8546H596.4726C602.7386 237.8546 607.8182 232.7749 607.8182 226.5089V181.1275C607.8182 174.8614 602.7386 169.7818 596.4726 169.7818H538.2184C531.9524 169.7818 526.8728 174.8614 526.8728 181.1275Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,241.79923,28.97657)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 144089.8C0 64511.18 64511.11 0 144089.6 0H883917.3C963495.8 0 1028007 64511.18 1028007 144089.8V720434.2C1028007 800012.8 963495.8 864524 883917.3 864524H144089.6C64511.11 864524 0 800012.8 0 720434.2Z'})
    x37 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 249.1312 174.91809)', 'font-size': '55', 'font-family': F['f01']})
    S(x37, 't0005', x='0 50.418508 77.9185 108.284008 132.9185 148.39 163.8615 194.22699 221.72699', y='-1365', n=9)
    x38 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 252.949 181.48249)', 'font-size': '55', 'font-family': F['f01']})
    S(x38, 't0006', x='0 41.250005 68.75 93.3845 123.75', y='-1365', n=5)
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M241.709 232.0725C241.709 239.8448 248.0097 246.1454 255.782 246.1454H382.5452C390.3175 246.1454 396.6182 239.8448 396.6182 232.0725V175.782C396.6182 168.0097 390.3175 161.7091 382.5452 161.7091H255.782C248.0097 161.7091 241.709 168.0097 241.709 175.782Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,111.80446,25.197129)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 178726.5C0 80018.6 80018.54 0 178726.4 0H1788620C1887327 0 1967346 80018.6 1967346 178726.5V893615.4C1967346 992323.3 1887327 1072342 1788620 1072342H178726.4C80018.54 1072342 0 992323.3 0 893615.4Z'})
    E(g31, 'path', {'transform': 'matrix(0,.00003589449,-.00003589449,-0,208.13187,88.3047)', 'stroke-width': '38100', 'stroke-linecap': 'butt', 'stroke-dasharray': '152400,114300', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H1238596V3266902H0Z'})
    E(g31, 'path', {'transform': 'matrix(0,.00003589449,-.00003589449,-0,223.94602,22.56144)', 'stroke-width': '38100', 'stroke-linecap': 'butt', 'stroke-dasharray': '152400,114300', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H1224741V4184072H0Z'})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M497.091 216.9636H509.6678V210.9636H497.0909ZM506.6678 222.9636 524.6678 213.9635 506.6678 204.9636Z', 'fill': P['c10']})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M41.74543 204.7454H131.8848V198.7454H41.74543ZM128.8848 210.7454 146.8848 201.7454 128.8848 192.7454Z', 'fill': P['c10']})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M189.2216 59.87276 173.2546 59.87272V53.87272L189.2216 53.87276ZM176.2545 65.87273 158.2546 56.87268 176.2546 47.87273Z', 'fill': P['c10']})
    x39 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 345.37763 198.9875)', 'font-size': '64', 'font-family': F['f02']})
    S(x39, 't0007', x='0 48.128004 96.832 143.232 189.63199 207.35999', y='-1365', n=6)
    x40 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 330.64659 246.82791)', 'font-size': '50', 'font-family': F['f03']})
    S(x40, 't0008', x='0 36.665006 61.880006 103.69501 131.76001 159.82501 179.29001 201.65502 218.27 240.63501 265.85 307.665 335.73 360.945 389.01 411.37504 439.44004', y='-1365', n=17)
    x41 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 376.28956 246.82791)', 'font-size': '50', 'font-family': F['f03']})
    S(x41, 't0009', x='0', y='-1365', n=1)
    x42 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 377.94206 246.82791)', 'font-size': '50', 'font-family': F['f03']})
    S(x42, 't0010', x='0 36.665006 50.430006 70.49501 92.86001', y='-1365', n=5)
    x43 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 350.90498 252.89499)', 'font-size': '50', 'font-family': F['f03']})
    S(x43, 't0011', x='0 26.355002 51.56', y='-1365', n=3)
    x44 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 359.05348 252.89499)', 'font-size': '50', 'font-family': F['f03']})
    S(x44, 't0012', x='0 13.75 38.95 59.000005', y='-1365', n=4)
    x45 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 119.15287 196.10314)', 'font-size': '55', 'font-family': F['f01']})
    S(x45, 't0013', x='0 30.3655 55 76.197 94.5285 122.0285 138.644 156.9755 196.5095 224.0095', y='-1365', n=10)
    x46 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 144.4531 196.10314)', 'font-size': '55', 'font-family': F['f01']})
    S(x46, 't0014', x='0', y='-1365', n=1)
    x47 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 146.27655 196.10314)', 'font-size': '55', 'font-family': F['f04']})
    S(x47, 't0015', x='0', y='-1365', n=1)
    x48 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 152.0842 196.10314)', 'font-size': '55', 'font-family': F['f01']})
    S(x48, 't0016', x='0 41.250005 83.07201 122.60601 162.14002 177.61151 207.977', y='-1365', n=7)
    x49 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 330.2602 238.07541)', 'font-size': '50', 'font-family': F['f03']})
    S(x49, 't0017', x='0 36.665006 61.880006 103.69501 131.76001 159.82501 179.29001 201.65502 218.27 243.485 269.85 292.21504 311.68003 336.89503 362.11003 384.47505', y='-1365', n=16)
    x50 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 370.14796 238.07541)', 'font-size': '50', 'font-family': F['f03']})
    S(x50, 't0018', x='0 26.355002 51.56', y='-1365', n=3)
    x51 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 378.29646 238.07541)', 'font-size': '50', 'font-family': F['f03']})
    S(x51, 't0019', x='0 13.75 38.95 59.000005', y='-1365', n=4)
    x52 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 235.96521 229.02454)', 'font-size': '55', 'font-family': F['f01']})
    S(x52, 't0020', x='0 41.250005 71.6155 101.981 129.481 150.678 175.31249', y='-1365', n=7)
    x53 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 231.9491 235.58892)', 'font-size': '55', 'font-family': F['f01']})
    S(x53, 't0021', x='0 30.3655 57.8655 88.231 118.596508 134.06801 161.56801 182.765 198.2365 225.7365', y='-1365', n=10)
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M746.1996 241.9402 747.8241 142.9874 741.8249 142.8889 740.2004 241.8417ZM753.7741 146.0855 745.0708 127.9402 735.7765 145.79Z', 'fill': P['c10']})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M596.1107 68.60001 485.2546 68.59994V62.59994L596.1107 62.60001ZM488.2546 74.59994 470.2546 65.59993 488.2546 56.59994Z', 'fill': P['c10']})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M207.6727 89.41794C207.6727 96.32664 213.2734 101.9272 220.182 101.9272H270.2178C277.1265 101.9272 282.7271 96.32664 282.7271 89.41794V30.00024C282.7271 23.09155 277.1265 17.49094 270.2178 17.49094H220.182C213.2734 17.49094 207.6727 23.09155 207.6727 30.00024Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,96.28867,90.94044)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 158868.1C0 71127.66 71127.66 0 158868.1 0H794322.8C882063.2 0 953190.8 71127.66 953190.8 158868.1V913472.9C953190.8 1001213 882063.2 1072341 794322.8 1072341H158868.1C71127.66 1072341 0 1001213 0 913472.9Z'})
    x54 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 297.32344 226.8364)', 'font-size': '64', 'font-family': F['f02']})
    S(x54, 't0022', x='0', y='-1365', n=1)
    x55 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 300.51448 226.8364)', 'font-size': '64', 'font-family': F['f02']})
    S(x55, 't0023', x='0 24.6336 45.830404 89.369609 123.17441 155.25762 173.01761 208.53762 240.62082 265.25444 293.90086', y='-1365', n=11)
    x56 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 331.85484 226.8364)', 'font-size': '64', 'font-family': F['f02']})
    S(x56, 't0024', x='0 48.128004 96.832 143.232 189.63199 207.35999', y='-1365', n=6)
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M654.7273 255.1998C654.7273 263.3335 661.321 269.9272 669.4547 269.9272H814.1089C822.2427 269.9272 828.8364 263.3335 828.8364 255.1998V196.2911C828.8364 188.1574 822.2427 181.5636 814.1089 181.5636H669.4547C661.321 181.5636 654.7273 188.1574 654.7273 196.2911Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,300.08299,14.355965)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 187039.2C0 83740.28 83740.28 0 187039.2 0H2024147C2127446 0 2211186 83740.28 2211186 187039.2V935178.8C2211186 1038478 2127446 1122218 2024147 1122218H187039.2C83740.28 1122218 0 1038478 0 935178.8Z'})
    x57 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 102.28099 253.1934)', 'font-size': '55', 'font-family': F['f01']})
    S(x57, 't0025', x='0 50.418508 77.9185 108.284008 132.9185 148.39 163.8615 194.22699 221.72699', y='-1365', n=9)
    x58 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 103.67821 259.75779)', 'font-size': '55', 'font-family': F['f01']})
    S(x58, 't0026', x='0 39.528505 67.0285 97.394008 118.59101 143.22551 172.447', y='-1365', n=7)
    g59 = E(g31, 'g', {'clip-path': 'url(#clip_4)'})
    x60 = E(g59, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.21981573 0 -0 .21764371 100.21736 108.19676)', 'font-size': '.000001', 'font-family': F['f05']})
    S(x60, 't0027', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417', y='-33.36', n=542)
    g61 = E(g31, 'g', {'clip-path': 'url(#clip_5)'})
    x62 = E(g61, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.7913365 0 -0 .7835171 -17.572192 622.7714)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x62, 't0028', x='148.712', y='-657.235', n=1)
    x63 = E(g61, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.7913365 0 -0 .7835171 -17.572192 622.7714)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x63, 't0029', x='155.492 159.05214 162.98467 167.90956 170.91945 174.69925 179.21689', y='-661.349', n=7)
    g64 = E(g31, 'g', {'clip-path': 'url(#clip_6)'})
    x65 = E(g64, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.18053299 0 -0 .17888497 32.882699 31.711731)', 'font-size': '.000001', 'font-family': F['f05']})
    S(x65, 't0030', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417', y='-33.36', n=542)
    g66 = E(g31, 'g', {'clip-path': 'url(#clip_7)'})
    x67 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6499187 0 -0 .6439857 -63.856996 454.6491)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x67, 't0031', x='148.712', y='-657.235', n=1)
    x68 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6499187 0 -0 .6439857 -63.856996 454.6491)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x68, 't0032', x='155.492 159.05214 162.98467 167.90956 170.91945 174.69925 179.21689', y='-661.349', n=7)
    g69 = E(g31, 'g', {'clip-path': 'url(#clip_8)'})
    x70 = E(g69, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.18443634 0 -0 .184713 82.314517 39.071817)', 'font-size': '.000001', 'font-family': F['f07']})
    S(x70, 't0033', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516', y='-35', n=514)
    x71 = E(g69, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.663971 0 -0 .66496708 -110.799907 461.43537)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x71, 't0034', x='290.549', y='-635.318', n=1)
    x72 = E(g69, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.663971 0 -0 .66496708 -110.799907 461.43537)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x72, 't0035', x='299.64', y='-639.431', n=1)
    x73 = E(g69, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.663971 0 -0 .66496708 -110.799907 461.43537)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x73, 't0036', x='302.753', y='-639.431', n=1)
    x74 = E(g69, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.663971 0 -0 .66496708 -110.799907 461.43537)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x74, 't0037', x='306.89', y='-639.431', n=1)
    x75 = E(g69, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.663971 0 -0 .66496708 -110.799907 461.43537)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x75, 't0038', x='313.116 317.0876', y='-639.431', n=2)
    g76 = E(g31, 'g', {'clip-path': 'url(#clip_9)'})
    x77 = E(g76, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.1391643 0 -0 .13946083 112.55042 54.189828)', 'font-size': '.000001', 'font-family': F['f08']})
    S(x77, 't0039', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417 .00032525426 .00032585435 .00032645445 .00032705454 .00032765463 .0003282547 .0003288548 .0003294549 .000330055 .00033065509 .00033125518 .00033185527 .00033245536 .00033305546 .00033365555 .00033425564 .00033485573 .0003354558 .0003360559 .000336656 .0003372561 .00033785619 .00033845628 .00033905637 .00033965647 .00034025656 .00034085665 .00034145674 .00034205683 .00034265693 .000343257 .0003438571 .0003444572 .00034505729 .00034565739 .00034625748 .00034685757 .00034745766 .00034805775 .00034865784 .00034925794 .00034985803 .0003504581 .0003510582 .0003516583 .0003522584 .00035285849 .00035345858 .00035405867 .00035465876 .00035525886 .00035585895 .00035645904 .00035705913 .0003576592 .0003582593 .0003588594 .0003594595 .00036005959 .00036065968 .00036125977 .00036185987 .00036245996 .00036306005 .00036366014 .00036426023 .00036486033 .0003654604 .0003660605 .0003666606 .00036726069 .00036786078 .00036846088 .00036906097 .00036966106 .00037026115 .00037086124 .00037146134 .00037206143 .0003726615', y='-184', n=622)
    x78 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x78, 't0040', x='236.404', y='-635.318', n=1)
    x79 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x79, 't0041', x='244.153', y='-639.431', n=1)
    x80 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x80, 't0042', x='247.266', y='-639.431', n=1)
    x81 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x81, 't0043', x='251.403', y='-639.431', n=1)
    x82 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x82, 't0044', x='257.63 261.6016', y='-639.431', n=2)
    x83 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x83, 't0045', x='267.98', y='-635.318', n=1)
    x84 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x84, 't0046', x='278.496', y='-635.318', n=1)
    x85 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x85, 't0047', x='283.477', y='-635.318', n=1)
    x86 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x86, 't0048', x='287.351', y='-635.318', n=1)
    x87 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x87, 't0049', x='293.301 296.4141 300.38499', y='-640.493', n=3)
    x88 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x88, 't0050', x='292.229', y='-631.925', n=1)
    x89 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x89, 't0051', x='296.2396', y='-631.925', n=1)
    x90 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x90, 't0052', x='298.6044', y='-631.925', n=1)
    x91 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x91, 't0053', x='303.873', y='-631.925', n=1)
    x92 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x92, 't0054', x='306.987', y='-631.925', n=1)
    x93 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x93, 't0055', x='310.996', y='-631.925', n=1)
    x94 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '4.9813', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x94, 't0056', x='314.109', y='-633.917', n=1)
    x95 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x95, 't0057', x='318.772', y='-635.318', n=1)
    x96 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x96, 't0058', x='323.2034', y='-635.318', n=1)
    x97 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x97, 't0059', x='328.005 331.1181 335.089', y='-639.431', n=3)
    x98 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x98, 't0060', x='338.701', y='-635.318', n=1)
    x99 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x99, 't0061', x='343.1324', y='-635.318', n=1)
    x100 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x100, 't0062', x='348.869 351.9821 355.95298', y='-639.431', n=3)
    x101 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x101, 't0063', x='359.565', y='-635.318', n=1)
    x102 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x102, 't0064', x='363.439', y='-635.318', n=1)
    x103 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x103, 't0065', x='285.137 289.56837 293.98979', y='-617.828', n=3)
    x104 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x104, 't0066', x='283.477', y='-599.851', n=1)
    x105 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x105, 't0067', x='287.351', y='-599.851', n=1)
    x106 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x106, 't0068', x='293.301', y='-605.026', n=1)
    x107 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x107, 't0069', x='296.415', y='-605.026', n=1)
    x108 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x108, 't0070', x='303.597', y='-605.026', n=1)
    x109 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x109, 't0071', x='292.229', y='-596.458', n=1)
    x110 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x110, 't0072', x='296.2396', y='-596.458', n=1)
    x111 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x111, 't0073', x='298.6044', y='-596.458', n=1)
    x112 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x112, 't0074', x='303.873', y='-596.458', n=1)
    x113 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x113, 't0075', x='306.987', y='-596.458', n=1)
    x114 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x114, 't0076', x='310.996', y='-596.458', n=1)
    x115 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '4.9813', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x115, 't0077', x='314.109', y='-598.45', n=1)
    x116 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x116, 't0078', x='318.772', y='-599.851', n=1)
    x117 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x117, 't0079', x='323.2034', y='-599.851', n=1)
    x118 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x118, 't0080', x='328.005', y='-603.964', n=1)
    x119 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x119, 't0081', x='331.118', y='-603.964', n=1)
    x120 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x120, 't0082', x='338.301', y='-603.964', n=1)
    x121 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x121, 't0083', x='341.913', y='-599.851', n=1)
    x122 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x122, 't0084', x='346.3444', y='-599.851', n=1)
    x123 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x123, 't0085', x='352.081', y='-603.964', n=1)
    x124 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x124, 't0086', x='355.194', y='-603.964', n=1)
    x125 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x125, 't0087', x='362.377', y='-603.964', n=1)
    x126 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x126, 't0088', x='365.988', y='-599.851', n=1)
    x127 = E(g76, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50099149 0 -0 .5020591 -5.9691727 352.7191)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x127, 't0089', x='369.863', y='-599.851', n=1)
    x128 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 317.3671 159.1039)', 'font-size': '55', 'font-family': F['f01']})
    S(x128, 't0090', x='0 27.5 48.697 67.0285 110.00001 140.36551 161.5625 177.034 222.8655 238.33699 262.9715 287.60603', y='-1365', n=12)
    x129 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 347.79576 159.1039)', 'font-size': '55', 'font-family': F['f01']})
    S(x129, 't0091', x='0 45.8315 73.3315 103.697 128.3315 143.803', y='-1365', n=6)
    x130 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 319.4755 165.66828)', 'font-size': '55', 'font-family': F['f01']})
    S(x130, 't0092', x='0 30.3655 57.8655 79.6345 107.1345 152.96599 177.60048 198.79747 223.43196 245.20098 260.66697 285.30149 312.80149 333.99848 349.46998 376.96998', y='-1365', n=16)
    g131 = E(g31, 'g', {'clip-path': 'url(#clip_10)'})
    x132 = E(g131, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.21192712 0 -0 .21312996 246.4241 55.084955)', 'font-size': '.000001', 'font-family': F['f09']})
    S(x132, 't0093', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538', y='-28', n=538)
    x133 = E(g131, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.7629377 0 -0 .767268 27.238036 541.27548)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x133, 't0094', x='287.065 292.29539 297.52577', y='-635.318', n=3)
    x134 = E(g131, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.7629377 0 -0 .767268 27.238036 541.27548)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x134, 't0095', x='302.756 309.30094 313.4887 317.89268 321.4319', y='-633.823', n=5)
    g135 = E(g31, 'g', {'clip-path': 'url(#clip_11)'})
    x136 = E(g135, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.13617268 0 -0 .136758 303.61384 50.31082)', 'font-size': '.000001', 'font-family': F['f10']})
    S(x136, 't0096', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417 .00032525426 .00032585435 .00032645445 .00032705454 .00032765463 .0003282547 .0003288548 .0003294549 .000330055 .00033065509 .00033125518 .00033185527 .00033245536 .00033305546 .00033365555 .00033425564 .00033485573 .0003354558 .0003360559 .000336656 .0003372561 .00033785619 .00033845628 .00033905637 .00033965647 .00034025656 .00034085665 .00034145674 .00034205683 .00034265693 .000343257 .0003438571 .0003444572 .00034505729 .00034565739 .00034625748 .00034685757 .00034745766 .00034805775 .00034865784 .00034925794 .00034985803 .0003504581 .0003510582 .0003516583 .0003522584 .00035285849 .00035345858 .00035405867 .00035465876 .00035525886 .00035585895 .00035645904 .00035705913 .0003576592 .0003582593 .0003588594 .0003594595 .00036005959 .00036065968 .00036125977 .00036185987 .00036245996 .00036306005 .00036366014 .00036426023 .00036486033 .0003654604 .0003660605 .0003666606 .00036726069 .00036786078 .00036846088 .00036906097 .00036966106 .00037026115', y='-96', n=618)
    x137 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x137, 't0097', x='231.688', y='-635.318', n=1)
    x138 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x138, 't0098', x='238.247', y='-635.318', n=1)
    x139 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x139, 't0099', x='242.121', y='-635.318', n=1)
    x140 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x140, 't0100', x='247.075', y='-635.318', n=1)
    x141 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x141, 't0101', x='250.949', y='-639.431', n=1)
    x142 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x142, 't0102', x='258.296', y='-635.318', n=1)
    x143 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x143, 't0103', x='271.026 276.0073 279.90968 284.89097 293.1928 295.96043', y='-635.318', n=6)
    x144 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x144, 't0104', x='301.496', y='-632.882', n=1)
    x145 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x145, 't0105', x='306.765', y='-632.882', n=1)
    x146 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x146, 't0106', x='309.878', y='-632.882', n=1)
    x147 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x147, 't0107', x='313.887', y='-632.882', n=1)
    x148 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x148, 't0108', x='317.001', y='-632.882', n=1)
    x149 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x149, 't0109', x='322.369', y='-632.882', n=1)
    x150 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x150, 't0110', x='328.0561', y='-632.882', n=1)
    x151 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x151, 't0111', x='331.17', y='-632.882', n=1)
    x152 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x152, 't0112', x='335.179', y='-632.882', n=1)
    x153 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x153, 't0113', x='338.79', y='-635.318', n=1)
    x154 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x154, 't0114', x='345.662', y='-635.318', n=1)
    x155 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x155, 't0115', x='349.536', y='-635.318', n=1)
    x156 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x156, 't0116', x='354.414', y='-633.519', n=1)
    x157 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x157, 't0117', x='358.4246', y='-633.519', n=1)
    x158 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x158, 't0118', x='360.7894', y='-633.519', n=1)
    x159 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x159, 't0119', x='366.058', y='-633.519', n=1)
    x160 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x160, 't0120', x='369.172', y='-633.519', n=1)
    x161 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x161, 't0121', x='373.181', y='-633.519', n=1)
    x162 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x162, 't0122', x='376.792', y='-635.318', n=1)
    x163 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x163, 't0123', x='350.649', y='-618.785', n=1)
    x164 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x164, 't0124', x='358.334 361.4471 364.5602 368.5311 370.78645', y='-617.291', n=5)
    x165 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49022178 0 -0 .4923288 190.09317 353.6938)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x165, 't0125', x='375.686', y='-618.785', n=1)
    g166 = E(g31, 'g', {'clip-path': 'url(#clip_12)'})
    x167 = E(g166, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.1650172 0 -0 .16506194 165.76178 15.5991749)', 'font-size': '.000001', 'font-family': F['f11']})
    S(x167, 't0126', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417 .00032525426 .00032585435 .00032645445 .00032705454 .00032765463 .0003282547 .0003288548 .0003294549 .000330055 .00033065509 .00033125518 .00033185527 .00033245536 .00033305546 .00033365555 .00033425564 .00033485573 .0003354558 .0003360559 .000336656 .0003372561 .00033785619 .00033845628 .00033905637 .00033965647 .00034025656 .00034085665 .00034145674 .00034205683 .00034265693 .000343257 .0003438571 .0003444572 .00034505729 .00034565739 .00034625748 .00034685757 .00034745766 .00034805775 .00034865784 .00034925794 .00034985803 .0003504581 .0003510582 .0003516583 .0003522584 .00035285849 .00035345858 .00035405867 .00035465876 .00035525886 .00035585895 .00035645904 .00035705913 .0003576592 .0003582593 .0003588594 .0003594595 .00036005959 .00036065968 .00036125977 .00036185987 .00036245996 .00036306005 .00036366014 .00036426023 .00036486033 .0003654604 .0003660605 .0003666606 .00036726069 .00036786078', y='-47', n=614)
    x168 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x168, 't0127', x='212.838', y='-635.318', n=1)
    x169 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x169, 't0128', x='217.716', y='-633.519', n=1)
    x170 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x170, 't0129', x='221.7266', y='-633.519', n=1)
    x171 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x171, 't0130', x='224.0914', y='-633.519', n=1)
    x172 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x172, 't0131', x='229.36', y='-633.519', n=1)
    x173 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x173, 't0132', x='232.474', y='-633.519', n=1)
    x174 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x174, 't0133', x='236.483', y='-633.519', n=1)
    x175 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x175, 't0134', x='242.862', y='-635.318', n=1)
    x176 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x176, 't0135', x='253.378 258.60838 263.83876', y='-635.318', n=3)
    x177 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x177, 't0136', x='269.069 275.61393 279.8017 284.20567 287.74488', y='-633.823', n=5)
    x178 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x178, 't0137', x='290.495', y='-635.318', n=1)
    x179 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x179, 't0138', x='294.37', y='-635.318', n=1)
    x180 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x180, 't0139', x='302.88', y='-639.431', n=1)
    x181 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x181, 't0140', x='305.993', y='-639.431', n=1)
    x182 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x182, 't0141', x='310.13', y='-639.431', n=1)
    x183 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x183, 't0142', x='316.357 320.32859', y='-639.431', n=2)
    x184 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x184, 't0143', x='323.939', y='-635.318', n=1)
    x185 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x185, 't0144', x='328.367', y='-635.318', n=1)
    x186 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x186, 't0145', x='336.116', y='-639.431', n=1)
    x187 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x187, 't0146', x='339.229', y='-639.431', n=1)
    x188 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x188, 't0147', x='343.366', y='-639.431', n=1)
    x189 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x189, 't0148', x='349.593 353.56459', y='-639.431', n=2)
    x190 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x190, 't0149', x='357.175', y='-635.318', n=1)
    x191 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x191, 't0150', x='361.603', y='-635.318', n=1)
    x192 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x192, 't0151', x='368.383 371.925 375.89936 380.08296 383.19255 386.73454 390.9181', y='-639.431', n=7)
    x193 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.5940617 0 -0 .5942231 39.052915 390.9489)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x193, 't0152', x='394.535', y='-635.318', n=1)
    g194 = E(g31, 'g', {'clip-path': 'url(#clip_13)'})
    x195 = E(g194, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.18484612 0 -0 .18616908 347.37638 72.49051)', 'font-size': '.000001', 'font-family': F['f12']})
    S(x195, 't0153', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538', y='-39', n=538)
    x196 = E(g194, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.66544619 0 -0 .6702085 154.20258 495.8004)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x196, 't0154', x='289.913', y='-635.318', n=1)
    x197 = E(g194, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.66544619 0 -0 .6702085 154.20258 495.8004)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x197, 't0155', x='294.791', y='-633.519', n=1)
    x198 = E(g194, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.66544619 0 -0 .6702085 154.20258 495.8004)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x198, 't0156', x='298.8016', y='-633.519', n=1)
    x199 = E(g194, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.66544619 0 -0 .6702085 154.20258 495.8004)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x199, 't0157', x='301.1664', y='-633.519', n=1)
    x200 = E(g194, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.66544619 0 -0 .6702085 154.20258 495.8004)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x200, 't0158', x='306.435', y='-633.519', n=1)
    x201 = E(g194, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.66544619 0 -0 .6702085 154.20258 495.8004)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x201, 't0159', x='309.549', y='-633.519', n=1)
    x202 = E(g194, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.66544619 0 -0 .6702085 154.20258 495.8004)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x202, 't0160', x='313.558', y='-633.519', n=1)
    x203 = E(g194, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.66544619 0 -0 .6702085 154.20258 495.8004)', 'font-size': '4.9813', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x203, 't0161', x='316.671', y='-635.511', n=1)
    g204 = E(g31, 'g', {'clip-path': 'url(#clip_14)'})
    x205 = E(g204, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.15142192 0 -0 .15282911 277.3563 104.21836)', 'font-size': '.000001', 'font-family': F['f13']})
    S(x205, 't0162', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417 .00032525426 .00032585435 .00032645445 .00032705454 .00032765463 .0003282547 .0003288548 .0003294549 .000330055 .00033065509 .00033125518 .00033185527 .00033245536 .00033305546 .00033365555 .00033425564 .00033485573 .0003354558 .0003360559 .000336656 .0003372561 .00033785619 .00033845628 .00033905637 .00033965647 .00034025656 .00034085665 .00034145674 .00034205683 .00034265693 .000343257 .0003438571 .0003444572 .00034505729 .00034565739 .00034625748 .00034685757 .00034745766 .00034805775 .00034865784 .00034925794 .00034985803 .0003504581 .0003510582 .0003516583 .0003522584 .00035285849 .00035345858', y='-41', n=590)
    x206 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x206, 't0163', x='261.794', y='-635.318', n=1)
    x207 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x207, 't0164', x='270.302', y='-635.318', n=1)
    x208 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x208, 't0165', x='280.818', y='-635.318', n=1)
    x209 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x209, 't0166', x='287.689', y='-635.318', n=1)
    x210 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x210, 't0167', x='291.564', y='-635.318', n=1)
    x211 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x211, 't0168', x='296.441', y='-633.519', n=1)
    x212 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x212, 't0169', x='300.4516', y='-633.519', n=1)
    x213 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x213, 't0170', x='302.8164', y='-633.519', n=1)
    x214 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x214, 't0171', x='308.086', y='-633.519', n=1)
    x215 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x215, 't0172', x='311.199', y='-633.519', n=1)
    x216 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x216, 't0173', x='315.208', y='-633.519', n=1)
    x217 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '4.9813', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x217, 't0174', x='318.322', y='-635.511', n=1)
    x218 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x218, 't0175', x='322.985', y='-635.318', n=1)
    x219 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x219, 't0176', x='327.412', y='-635.318', n=1)
    x220 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x220, 't0177', x='335.098 338.8513 342.82078', y='-633.823', n=3)
    x221 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.54511877 0 -0 .5501847 134.52722 451.72007)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x221, 't0178', x='345.579', y='-635.318', n=1)
    g222 = E(g31, 'g', {'clip-path': 'url(#clip_15)'})
    g223 = E(g222, 'g', {'clip-path': 'url(#clip_16)'})
    g224 = E(g223, 'g', {'mask': 'url(#mask_17)'})
    g225 = E(g224, 'g', {'transform': 'matrix(.05672353,0,0,.057111924,5.8294899,25.744126)'})
    E(g225, 'image', {'id': 'image_19', 'width': '256', 'height': '256', 'xlink:href': IMG('img_9466807dff.png')})
    x226 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 7.6374056 162.3861)', 'font-size': '55', 'font-family': F['f01']})
    S(x226, 't0179', x='0 41.250005 63.019006 87.65351', y='-1365', n=4)
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,1.9008024,1.9233704)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H10903527V3737956H0Z'})
    g227 = E(g31, 'g', {'clip-path': 'url(#clip_20)'})
    x228 = E(g227, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.1572862 0 -0 .15768096 277.65467 115.25847)', 'font-size': '.000001', 'font-family': F['f14']})
    S(x228, 't0180', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417 .00032525426 .00032585435 .00032645445 .00032705454 .00032765463 .0003282547 .0003288548 .0003294549 .000330055 .00033065509 .00033125518 .00033185527 .00033245536 .00033305546 .00033365555 .00033425564 .00033485573 .0003354558 .0003360559 .000336656 .0003372561 .00033785619 .00033845628 .00033905637 .00033965647 .00034025656 .00034085665 .00034145674 .00034205683 .00034265693 .000343257 .0003438571 .0003444572 .00034505729 .00034565739 .00034625748 .00034685757 .00034745766 .00034805775 .00034865784', y='-41', n=582)
    x229 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x229, 't0181', x='263.295', y='-635.318', n=1)
    x230 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x230, 't0182', x='270.867', y='-635.318', n=1)
    x231 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x231, 't0183', x='281.383', y='-635.318', n=1)
    x232 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x232, 't0184', x='286.188', y='-635.318', n=1)
    x233 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x233, 't0185', x='290.063', y='-635.318', n=1)
    x234 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x234, 't0186', x='294.94', y='-633.519', n=1)
    x235 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x235, 't0187', x='298.9506', y='-633.519', n=1)
    x236 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x236, 't0188', x='301.3154', y='-633.519', n=1)
    x237 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x237, 't0189', x='306.585', y='-633.519', n=1)
    x238 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x238, 't0190', x='309.698', y='-633.519', n=1)
    x239 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x239, 't0191', x='313.707', y='-633.519', n=1)
    x240 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '4.9813', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x240, 't0192', x='316.821', y='-635.511', n=1)
    x241 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x241, 't0193', x='321.484', y='-635.318', n=1)
    x242 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x242, 't0194', x='325.912', y='-635.318', n=1)
    x243 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x243, 't0195', x='333.597 337.35029 341.31977', y='-633.823', n=3)
    x244 = E(g227, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.56623008 0 -0 .56765148 128.41327 473.7924)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x244, 't0196', x='344.078', y='-635.318', n=1)
    x245 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 81.36281 146.77082)', 'font-size': '64', 'font-family': F['f02']})
    S(x245, 't0197', x='0 32.0832 56.742399', y='-1365', n=3)
    x246 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 89.11243 146.77082)', 'font-size': '64', 'font-family': F['f02']})
    S(x246, 't0198', x='0 59.008005 91.0912 126.611209 155.2576 173.0176 190.77759 226.29759 258.3808 279.5776 311.6608 343.744 372.3904 407.9104 432.544 453.7408 485.824 514.4704 549.9904 578.63687 603.84646 635.9296 660.5632 689.2096 714.4192', y='-1365', n=25)
    x247 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 81.36281 154.42926)', 'font-size': '64', 'font-family': F['f02']})
    S(x247, 't0199', x='0 25.209603 60.729604 89.37601 118.02241 135.78241 155.264 173.024 201.6704 233.7536 258.3872 276.14723 308.2304', y='-1365', n=13)
    x248 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 192.0758 187.54956)', 'font-size': '55', 'font-family': F['f01']})
    S(x248, 't0200', x='0 50.418508 77.9185 108.284008 132.9185 148.39 163.8615 194.22699 221.72699', y='-1365', n=9)
    x249 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 193.47306 194.11396)', 'font-size': '55', 'font-family': F['f01']})
    S(x249, 't0201', x='0 39.528505 67.0285 97.394008 118.59101 143.22551 172.447', y='-1365', n=7)
    g250 = E(g31, 'g', {'clip-path': 'url(#clip_21)'})
    x251 = E(g250, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.15356924 0 -0 .153622 220.465 128.38724)', 'font-size': '.000001', 'font-family': F['f15']})
    S(x251, 't0202', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417 .00032525426 .00032585435 .00032645445 .00032705454 .00032765463 .0003282547 .0003288548 .0003294549 .000330055 .00033065509 .00033125518 .00033185527 .00033245536 .00033305546 .00033365555 .00033425564 .00033485573 .0003354558 .0003360559 .000336656 .0003372561 .00033785619 .00033845628 .00033905637 .00033965647 .00034025656 .00034085665 .00034145674 .00034205683 .00034265693 .000343257 .0003438571 .0003444572 .00034505729 .00034565739 .00034625748 .00034685757 .00034745766 .00034805775 .00034865784 .00034925794 .00034985803 .0003504581 .0003510582 .0003516583 .0003522584 .00035285849 .00035345858 .00035405867 .00035465876 .00035525886 .00035585895', y='-101', n=594)
    x252 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x252, 't0203', x='260.945', y='-635.318', n=1)
    x253 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x253, 't0204', x='268.694', y='-639.431', n=1)
    x254 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x254, 't0205', x='271.807', y='-639.431', n=1)
    x255 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x255, 't0206', x='275.944', y='-639.431', n=1)
    x256 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x256, 't0207', x='282.323', y='-635.318', n=1)
    x257 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x257, 't0208', x='292.2856', y='-635.318', n=1)
    x258 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x258, 't0209', x='300.034', y='-639.431', n=1)
    x259 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x259, 't0210', x='303.148', y='-639.431', n=1)
    x260 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x260, 't0211', x='307.285', y='-639.431', n=1)
    x261 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x261, 't0212', x='313.511 317.48258', y='-639.431', n=2)
    x262 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x262, 't0213', x='321.094', y='-635.318', n=1)
    x263 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x263, 't0214', x='292.286', y='-620.374', n=1)
    x264 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x264, 't0215', x='296.16', y='-620.374', n=1)
    x265 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x265, 't0216', x='301.038', y='-618.575', n=1)
    x266 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x266, 't0217', x='305.0486', y='-618.575', n=1)
    x267 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x267, 't0218', x='307.4134', y='-618.575', n=1)
    x268 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x268, 't0219', x='312.682', y='-618.575', n=1)
    x269 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x269, 't0220', x='315.795', y='-618.575', n=1)
    x270 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x270, 't0221', x='319.805', y='-618.575', n=1)
    x271 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '4.9813', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x271, 't0222', x='322.918', y='-620.567', n=1)
    x272 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x272, 't0223', x='327.581', y='-620.374', n=1)
    x273 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x273, 't0224', x='332.0124', y='-620.374', n=1)
    x274 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x274, 't0225', x='336.2644', y='-620.374', n=1)
    x275 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x275, 't0226', x='340.6958', y='-620.374', n=1)
    x276 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.55284926 0 -0 .5530393 76.16322 469.427)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x276, 't0227', x='346.428', y='-620.374', n=1)
    x277 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 34.372243 218.68067)', 'font-size': '64', 'font-family': F['f02']})
    S(x277, 't0228', x='0 32.0832 56.7168 77.913608 121.45281 155.25762 187.34082 205.10082 240.62082 272.704 297.33763 315.09764 347.18083 382.7008 403.8976 435.9808 468.064 496.71043 532.2304 556.86398 578.0608 610.144 638.7904 674.3104 702.95687 728.16647 760.24966 784.88327 813.52969 838.73928', y='-1365', n=30)
    x278 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 34.372243 226.33911)', 'font-size': '64', 'font-family': F['f02']})
    S(x278, 't0229', x='0 48.128004 88.23041 109.42721 128.9088 157.55519 186.20159 221.72159 257.24159 289.32478 317.9712', y='-1365', n=11)
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M617.091 216.9636H640.2158V210.9636H617.0909ZM637.2158 222.9636 655.2158 213.9635 637.2158 204.9636Z', 'fill': P['c10']})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M289.4909 87.67237C289.4909 95.42462 295.7754 101.7091 303.5276 101.7091H430.3633C438.1156 101.7091 444.4 95.42462 444.4 87.67237V31.52764C444.4 23.77539 438.1156 17.49095 430.3633 17.49095H303.5276C295.7754 17.49095 289.4909 23.77539 289.4909 31.52764Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,133.5863,91.039859)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 178266C0 79812.39 79812.36 0 178265.9 0H1789079C1887533 0 1967345 79812.39 1967345 178266V891304C1967345 989757.6 1887533 1069570 1789079 1069570H178265.9C79812.36 1069570 0 989757.6 0 891304Z'})
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M77.41818 80.54529C77.41818 86.81132 82.4978 91.89094 88.76382 91.89094H147.018C153.284 91.89094 158.3636 86.81132 158.3636 80.54529V35.16384C158.3636 28.89781 153.284 23.81819 147.018 23.81819H88.76382C82.4978 23.81819 77.41818 28.89781 77.41818 35.16384Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g31, 'path', {'transform': 'matrix(.00003589449,0,0,.00003589449,36.910848,95.515567)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 144089.8C0 64511.18 64511.11 0 144089.6 0H883917.3C963495.8 0 1028007 64511.18 1028007 144089.8V720434.2C1028007 800012.8 963495.8 864524 883917.3 864524H144089.6C64511.11 864524 0 800012.8 0 720434.2Z'})
    x279 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 141.42218 261.64753)', 'font-size': '55', 'font-family': F['f01']})
    S(x279, 't0230', x='0 30.3655 55 76.197 94.5285 122.0285 138.644 156.9755 196.5095 224.0095', y='-1365', n=10)
    x280 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 166.72241 261.64753)', 'font-size': '55', 'font-family': F['f01']})
    S(x280, 't0231', x='0', y='-1365', n=1)
    x281 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 168.5458 261.64753)', 'font-size': '55', 'font-family': F['f04']})
    S(x281, 't0232', x='0', y='-1365', n=1)
    x282 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 174.35352 261.64753)', 'font-size': '55', 'font-family': F['f01']})
    S(x282, 't0233', x='0 41.250005 83.07201 122.60601 162.14002 177.61151 207.977', y='-1365', n=7)
    x283 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 41.449724 239.46787)', 'font-size': '55', 'font-family': F['f01']})
    S(x283, 't0234', x='0 37.2405 66.456508 93.956508 109.42801 139.7935 167.2935 188.4905 203.96199 231.46199 261.8275', y='-1365', n=11)
    x284 = E(g31, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.099460359 0 -0 .099460359 47.261934 246.03226)', 'font-size': '55', 'font-family': F['f01']})
    S(x284, 't0235', x='0 41.250005 68.75 93.3845 123.75', y='-1365', n=5)
    E(g31, 'path', {'transform': 'matrix(.45586,0,0,-.45586,1.6189957,137.40497)', 'd': 'M59.9237 66.08937H20.85457V186.7455H26.85457V69.08937L23.85457 72.08937H59.9237ZM14.85457 183.7454 23.85457 201.7454 32.85457 183.7454Z', 'fill': P['c10']})
    g285 = E(g31, 'g', {'clip-path': 'url(#clip_22)'})
    x286 = E(g285, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.21230936 0 -0 .21312863 44.420118 120.23147)', 'font-size': '.000001', 'font-family': F['f16']})
    S(x286, 't0236', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538', y='-28', n=538)
    x287 = E(g285, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.7643135 0 -0 .76726296 -177.87879 606.4192)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x287, 't0237', x='290.766 295.99638 301.22676', y='-635.318', n=3)
    x288 = E(g285, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.7643135 0 -0 .76726296 -177.87879 606.4192)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x288, 't0238', x='306.457 309.999 313.75718 317.73155', y='-633.823', n=4)
    g289 = E(g31, 'g', {'clip-path': 'url(#clip_23)'})
    x290 = E(g289, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.21981606 0 -0 .21764371 190.03003 42.453485)', 'font-size': '.000001', 'font-family': F['f05']})
    S(x290, 't0239', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417', y='-33.36', n=542)
    g291 = E(g31, 'g', {'clip-path': 'url(#clip_24)'})
    x292 = E(g291, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.79133787 0 -0 .7835171 72.240329 557.02798)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x292, 't0240', x='148.712', y='-657.235', n=1)
    x293 = E(g291, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.79133787 0 -0 .7835171 72.240329 557.02798)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x293, 't0241', x='155.492 159.05214 162.98467 167.90956 170.91945 174.69925 179.21689', y='-661.349', n=7)
    g294 = E(g31, 'g', {'clip-path': 'url(#clip_25)'})
    x295 = E(g294, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.18461782 0 -0 .18504279 121.70082 85.71874)', 'font-size': '.000001', 'font-family': F['f17']})
    S(x295, 't0242', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417 .00032525426 .00032585435 .00032645445 .00032705454 .00032765463 .0003282547 .0003288548 .0003294549 .000330055 .00033065509 .00033125518 .00033185527 .00033245536 .00033305546 .00033365555 .00033425564 .00033485573 .0003354558 .0003360559 .000336656 .0003372561 .00033785619 .00033845628 .00033905637 .00033965647 .00034025656 .00034085665 .00034145674 .00034205683 .00034265693 .000343257 .0003438571 .0003444572 .00034505729 .00034565739 .00034625748 .00034685757 .00034745766 .00034805775 .00034865784 .00034925794 .00034985803 .0003504581 .0003510582 .0003516583 .0003522584 .00035285849 .00035345858', y='-43', n=590)
    x296 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x296, 't0243', x='242.289', y='-635.318', n=1)
    x297 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x297, 't0244', x='251.38', y='-639.431', n=1)
    x298 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x298, 't0245', x='254.493', y='-639.431', n=1)
    x299 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x299, 't0246', x='258.63', y='-639.431', n=1)
    x300 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x300, 't0247', x='265.009', y='-635.318', n=1)
    x301 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x301, 't0248', x='275.525 280.75538 285.98576', y='-635.318', n=3)
    x302 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x302, 't0249', x='291.216 294.758 298.51618 302.48356', y='-633.823', n=4)
    x303 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x303, 't0250', x='305.24', y='-635.318', n=1)
    x304 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x304, 't0251', x='309.114', y='-635.318', n=1)
    x305 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x305, 't0252', x='315.894 319.436 323.41038 327.59397 330.70356 334.24555 338.4291', y='-639.431', n=7)
    x306 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x306, 't0253', x='342.046', y='-635.318', n=1)
    x307 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x307, 't0254', x='346.474', y='-635.318', n=1)
    x308 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x308, 't0255', x='354.223', y='-639.431', n=1)
    x309 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x309, 't0256', x='357.336', y='-639.431', n=1)
    x310 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x310, 't0257', x='361.473', y='-639.431', n=1)
    x311 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.6646243 0 -0 .66615417 -39.517137 507.24488)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x311, 't0258', x='365.085', y='-635.318', n=1)
    g312 = E(g31, 'g', {'clip-path': 'url(#clip_26)'})
    x313 = E(g312, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.16034006 0 -0 .1612875 22.936659 40.165887)', 'font-size': '.000001', 'font-family': F['f18']})
    S(x313, 't0259', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417 .00032525426 .00032585435 .00032645445 .00032705454 .00032765463 .0003282547 .0003288548 .0003294549 .000330055 .00033065509 .00033125518 .00033185527 .00033245536 .00033305546 .00033365555 .00033425564', y='-37', n=558)
    x314 = E(g312, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.577224 0 -0 .58063527 -130.77368 407.54545)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x314, 't0260', x='266.204', y='-635.318', n=1)
    x315 = E(g312, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.577224 0 -0 .58063527 -130.77368 407.54545)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x315, 't0261', x='276.933', y='-635.318', n=1)
    x316 = E(g312, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.577224 0 -0 .58063527 -130.77368 407.54545)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x316, 't0262', x='287.45 292.4313', y='-635.318', n=2)
    x317 = E(g312, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.577224 0 -0 .58063527 -130.77368 407.54545)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x317, 't0263', x='300.116 303.2291 306.3422 310.31309 312.56843', y='-633.823', n=5)
    x318 = E(g312, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.577224 0 -0 .58063527 -130.77368 407.54545)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x318, 't0264', x='317.468', y='-635.318', n=1)
    x319 = E(g312, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.577224 0 -0 .58063527 -130.77368 407.54545)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x319, 't0265', x='321.895', y='-635.318', n=1)
    x320 = E(g312, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.577224 0 -0 .58063527 -130.77368 407.54545)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x320, 't0266', x='329.581 333.3343 337.30378', y='-633.823', n=3)
    x321 = E(g312, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.577224 0 -0 .58063527 -130.77368 407.54545)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x321, 't0267', x='340.062', y='-635.318', n=1)
    g322 = E(g31, 'g', {'clip-path': 'url(#clip_27)'})
    x323 = E(g322, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.13911452 0 -0 .13892024 136.61985 119.933109)', 'font-size': '.000001', 'font-family': F['f19']})
    S(x323, 't0268', x='0 .00000060010009 .0000012002001 .0000018003002 .0000024004003 .0000030005004 .0000036006005 .0000042007006 .0000048008007 .0000054009008 .0000060010008 .0000066011009 .000007201201 .000007801301 .000008401401 .000009001501 .000009601601 .000010201701 .000010801801 .000011401901 .000012002001 .000012602101 .000013202201 .0000138023019 .000014402402 .000015002502 .000015602602 .000016202703 .000016802802 .000017402901 .000018003 .0000186031 .000019203199 .000019803298 .000020403397 .000021003496 .000021603595 .000022203695 .000022803794 .000023403893 .000024003992 .00002460409 .00002520419 .00002580429 .000026404389 .000027004488 .000027604587 .000028204686 .000028804785 .000029404885 .000030004984 .000030605084 .00003120518 .00003180528 .00003240538 .00003300548 .00003360558 .000034205679 .000034805778 .000035405877 .000036005976 .000036606075 .000037206174 .000037806274 .00003840637 .00003900647 .00003960657 .00004020667 .000040806769 .000041406869 .000042006968 .000042607067 .000043207166 .000043807265 .000044407364 .000045007463 .00004560756 .00004620766 .00004680776 .00004740786 .000048007959 .000048608058 .000049208158 .000049808257 .000050408356 .000051008455 .000051608554 .000052208653 .00005280875 .00005340885 .00005400895 .00005460905 .000055209149 .000055809248 .000056409347 .000057009447 .000057609546 .000058209645 .000058809744 .000059409843 .00006000994 .00006061004 .00006121014 .00006181024 .00006241034 .00006301044 .00006361054 .00006421064 .00006481074 .00006541084 .000066010939 .000066611039 .000067211138 .000067811237 .00006841133 .00006901143 .00006961153 .00007021163 .00007081173 .00007141183 .00007201193 .00007261203 .000073212129 .000073812228 .000074412328 .00007501242 .00007561252 .00007621262 .00007681272 .00007741282 .00007801292 .00007861302 .00007921312 .00007981322 .000080413319 .000081013418 .000081613517 .00008221361 .00008281371 .00008341381 .00008401391 .00008461401 .00008521411 .00008581421 .00008641431 .00008701441 .000087614509 .000088214608 .000088814707 .0000894148 .0000900149 .000090615 .0000912151 .0000918152 .0000924153 .0000930154 .0000936155 .0000942156 .000094815699 .000095415798 .000096015897 .00009661599 .00009721609 .00009781619 .00009841629 .00009901639 .00009961649 .00010021659 .00010081669 .00010141679 .000102016889 .000102616988 .000103217087 .00010381718 .00010441728 .00010501738 .00010561748 .00010621758 .00010681768 .00010741778 .00010801788 .00010861798 .000109218079 .000109818178 .000110418277 .00011101837 .00011161847 .00011221857 .00011281867 .00011341877 .00011401887 .00011461897 .00011521907 .000115819169 .000116419269 .000117019368 .000117619467 .00011821956 .00011881966 .00011941976 .00012001986 .00012061996 .00012122006 .00012182016 .00012242026 .00012302037 .00012362047 .00012422058 .00012482068 .00012542079 .0001260209 .000126621 .00012722111 .00012782122 .00012842132 .00012902143 .00012962154 .00013022164 .00013082175 .00013142186 .00013202196 .00013262207 .00013322218 .00013382228 .00013442239 .00013502249 .0001356226 .0001362227 .00013682281 .00013742292 .00013802303 .00013862313 .00013922324 .00013982335 .00014042345 .00014102356 .00014162367 .00014222377 .00014282388 .00014342398 .00014402409 .0001446242 .0001452243 .00014582441 .00014642452 .00014702462 .00014762473 .00014822484 .00014882494 .00014942505 .00015002516 .00015062526 .00015122537 .00015182547 .00015242558 .00015302569 .00015362579 .0001542259 .000154826 .00015542611 .00015602622 .00015662633 .00015722643 .00015782654 .00015842665 .00015902675 .00015962686 .00016022696 .00016082707 .00016142718 .00016202728 .00016262739 .0001632275 .0001638276 .0001644277 .00016502782 .00016562792 .00016622803 .00016682814 .00016742824 .00016802835 .00016862845 .00016922856 .00016982867 .00017042877 .00017102888 .00017162899 .00017222909 .0001728292 .0001734293 .00017402941 .00017462952 .00017522963 .00017582973 .00017642984 .00017702994 .00017763005 .00017823016 .00017883026 .00017943037 .00018003048 .00018063058 .00018123069 .0001818308 .0001824309 .000183031 .00018363112 .00018423122 .00018483133 .00018543143 .00018603154 .00018663165 .00018723175 .00018783186 .00018843197 .00018903207 .00018963218 .00019023229 .00019083239 .0001914325 .0001920326 .00019263271 .00019323282 .00019383292 .00019443303 .00019503314 .00019563324 .00019623335 .00019683346 .00019743356 .00019803367 .00019863378 .00019923388 .00019983399 .0002004341 .0002010342 .0002016343 .00020223441 .00020283452 .00020343463 .00020403473 .00020463484 .00020523495 .00020583505 .00020643516 .00020703527 .00020763537 .00020823548 .00020883559 .00020943569 .0002100358 .0002106359 .00021123601 .00021183612 .00021243622 .00021303633 .00021363644 .00021423654 .00021483665 .00021543676 .00021603686 .00021663697 .00021723708 .00021783718 .00021843729 .00021903739 .0002196375 .0002202376 .00022083771 .00022143782 .00022203793 .00022263803 .00022323814 .00022383825 .00022443835 .00022503846 .00022563857 .00022623867 .00022683878 .00022743888 .00022803899 .0002286391 .0002292392 .00022983931 .00023043942 .00023103952 .00023163963 .00023223974 .00023283984 .00023343995 .00023404006 .00023464016 .00023524027 .00023584037 .00023644048 .00023704059 .00023764069 .0002382408 .0002388409 .00023944101 .00024004112 .00024064123 .00024124133 .00024184144 .00024244155 .00024304165 .00024364176 .00024424186 .00024484195 .00024544204 .00024604213 .00024664223 .0002472423 .0002478424 .0002484425 .00024904259 .00024964268 .00025024278 .00025084287 .00025144296 .00025204305 .00025264314 .00025324324 .00025384333 .0002544434 .0002550435 .0002556436 .0002562437 .00025684379 .00025744388 .00025804397 .00025864406 .00025924415 .00025984425 .00026044434 .00026104443 .0002616445 .0002622446 .0002628447 .0002634448 .00026404489 .00026464498 .00026524507 .00026584517 .00026644526 .00026704535 .00026764544 .00026824553 .00026884562 .0002694457 .0002700458 .0002706459 .00027124599 .00027184608 .00027244618 .00027304627 .00027364636 .00027424645 .00027484654 .00027544664 .00027604673 .0002766468 .0002772469 .000277847 .00027844709 .00027904719 .00027964728 .00028024737 .00028084746 .00028144755 .00028204765 .00028264774 .00028324783 .0002838479 .000284448 .0002850481 .0002856482 .00028624829 .00028684838 .00028744847 .00028804856 .00028864866 .00028924875 .00028984884 .00029044893 .00029104902 .0002916491 .0002922492 .0002928493 .00029344939 .00029404948 .00029464958 .00029524967 .00029584976 .00029644985 .00029704994 .00029765004 .00029825013 .0002988502 .0002994503 .0003000504 .00030065049 .00030125059 .00030185068 .00030245077 .00030305086 .00030365095 .00030425105 .00030485114 .00030545123 .0003060513 .0003066514 .0003072515 .0003078516 .00030845169 .00030905178 .00030965187 .00031025196 .00031085206 .00031145215 .00031205224 .00031265233 .0003132524 .0003138525 .0003144526 .0003150527 .00031565279 .00031625288 .00031685298 .00031745307 .00031805316 .00031865325 .00031925334 .00031985343 .00032045353 .0003210536 .0003216537 .0003222538 .00032285389 .00032345399 .00032405408 .00032465417 .00032525426 .00032585435 .00032645445 .00032705454 .00032765463 .0003282547 .0003288548 .0003294549 .000330055 .00033065509 .00033125518 .00033185527 .00033245536 .00033305546 .00033365555 .00033425564 .00033485573 .0003354558 .0003360559 .000336656 .0003372561 .00033785619 .00033845628 .00033905637 .00033965647 .00034025656 .00034085665 .00034145674 .00034205683 .00034265693 .000343257 .0003438571 .0003444572 .00034505729 .00034565739 .00034625748 .00034685757 .00034745766 .00034805775 .00034865784 .00034925794 .00034985803 .0003504581 .0003510582 .0003516583 .0003522584 .00035285849 .00035345858 .00035405867 .00035465876 .00035525886 .00035585895 .00035645904 .00035705913 .0003576592 .0003582593 .0003588594 .0003594595 .00036005959 .00036065968 .00036125977 .00036185987 .00036245996 .00036306005 .00036366014 .00036426023 .00036486033 .0003654604 .0003660605 .0003666606 .00036726069 .00036786078 .00036846088 .00036906097 .00036966106 .00037026115', y='-184', n=618)
    g324 = E(g31, 'g', {'clip-path': 'url(#clip_28)'})
    x325 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x325, 't0269', x='241.503', y='-635.318', n=1)
    x326 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x326, 't0270', x='249.252', y='-639.431', n=1)
    x327 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x327, 't0271', x='252.365', y='-639.431', n=1)
    x328 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x328, 't0272', x='256.502', y='-639.431', n=1)
    x329 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x329, 't0273', x='262.881', y='-635.318', n=1)
    x330 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x330, 't0274', x='273.397', y='-635.318', n=1)
    x331 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x331, 't0275', x='278.378', y='-635.318', n=1)
    x332 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x332, 't0276', x='282.252', y='-635.318', n=1)
    x333 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x333, 't0277', x='288.202 291.3151 295.28599', y='-640.493', n=3)
    x334 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x334, 't0278', x='287.13', y='-631.925', n=1)
    x335 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x335, 't0279', x='291.1406', y='-631.925', n=1)
    x336 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x336, 't0280', x='293.5054', y='-631.925', n=1)
    x337 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x337, 't0281', x='298.775', y='-631.925', n=1)
    x338 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x338, 't0282', x='301.888', y='-631.925', n=1)
    x339 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x339, 't0283', x='305.897', y='-631.925', n=1)
    x340 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '4.9813', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x340, 't0284', x='309.01', y='-633.917', n=1)
    x341 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x341, 't0285', x='313.674', y='-635.318', n=1)
    x342 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x342, 't0286', x='318.1054', y='-635.318', n=1)
    x343 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x343, 't0287', x='322.906 326.0191 329.99', y='-639.431', n=3)
    x344 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x344, 't0288', x='333.602', y='-635.318', n=1)
    x345 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x345, 't0289', x='338.0334', y='-635.318', n=1)
    x346 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x346, 't0290', x='343.77 346.8831 350.85398', y='-639.431', n=3)
    x347 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x347, 't0291', x='354.466', y='-635.318', n=1)
    x348 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x348, 't0292', x='358.341', y='-635.318', n=1)
    x349 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x349, 't0293', x='280.038 284.46937 288.89079', y='-617.828', n=3)
    x350 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x350, 't0294', x='278.378', y='-599.851', n=1)
    x351 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x351, 't0295', x='282.252', y='-599.851', n=1)
    x352 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x352, 't0296', x='288.202', y='-605.026', n=1)
    x353 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x353, 't0297', x='291.316', y='-605.026', n=1)
    x354 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x354, 't0298', x='298.498', y='-605.026', n=1)
    x355 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x355, 't0299', x='287.13', y='-596.458', n=1)
    x356 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x356, 't0300', x='291.1406', y='-596.458', n=1)
    x357 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x357, 't0301', x='293.5054', y='-596.458', n=1)
    x358 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x358, 't0302', x='298.774', y='-596.458', n=1)
    x359 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x359, 't0303', x='301.888', y='-596.458', n=1)
    x360 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x360, 't0304', x='305.897', y='-596.458', n=1)
    x361 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '4.9813', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x361, 't0305', x='309.01', y='-598.45', n=1)
    x362 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x362, 't0306', x='313.673', y='-599.851', n=1)
    x363 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x363, 't0307', x='318.1044', y='-599.851', n=1)
    x364 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x364, 't0308', x='322.906', y='-603.964', n=1)
    x365 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x365, 't0309', x='326.02', y='-603.964', n=1)
    x366 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x366, 't0310', x='333.202', y='-603.964', n=1)
    x367 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x367, 't0311', x='336.814', y='-599.851', n=1)
    x368 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x368, 't0312', x='341.2454', y='-599.851', n=1)
    x369 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x369, 't0313', x='346.982', y='-603.964', n=1)
    x370 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x370, 't0314', x='350.095', y='-603.964', n=1)
    x371 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '6.9738', 'font-family': F['f06']})
    S(x371, 't0315', x='357.278', y='-603.964', n=1)
    x372 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06']})
    S(x372, 't0316', x='360.889', y='-599.851', n=1)
    x373 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.50081238 0 -0 .50011309 15.638578 417.30525)', 'font-size': '9.9626', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x373, 't0317', x='364.764', y='-599.851', n=1)
    return root


def _css_size():
    """Kích thước canvas theo CSS px (SVG không đơn vị = px; 'pt' = 4/3 px)."""
    def conv(v):
        m = re.match(r'\s*([0-9.]+)\s*(pt|px)?', v)
        num, unit = float(m.group(1)), m.group(2)
        return num * 4 / 3 if unit == 'pt' else num, (96 if unit != 'pt' else 72)
    (w, base), (h, _) = conv(CANVAS['width']), conv(CANVAS['height'])
    # Hình trích từ PDF: 1 đơn vị = 1 pt trên giấy, nên DPI tính theo 72 đơn vị / inch.
    units_per_inch = 72.0 if not CANVAS['width'].strip().endswith('px') else 96.0
    return w, h, units_per_inch


def _chrome_exe():
    import os
    import shutil
    for c in (os.environ.get('CHROME_PATH'), '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              '/Applications/Chromium.app/Contents/MacOS/Chromium', shutil.which('google-chrome') or ''):
        if c and os.path.exists(c):
            return c
    return None


def render_chrome(svg_path, png_path, pdf_path, dpi):
    from playwright.sync_api import sync_playwright
    w, h, upi = _css_size()
    scale = dpi / upi
    with sync_playwright() as p:
        exe = _chrome_exe()
        browser = p.chromium.launch(**({'executable_path': exe} if exe else {}))
        page = browser.new_page(viewport={'width': max(1, int(w + 0.999)), 'height': max(1, int(h + 0.999))},
                                device_scale_factor=scale)
        page.goto(Path(svg_path).resolve().as_uri())
        png_path.write_bytes(page.screenshot(clip={'x': 0, 'y': 0, 'width': w, 'height': h}, omit_background=False))
        # Giữ đúng khổ giấy của hình gốc: 1 đơn vị SVG = 1 pt (như trang PDF bài báo).
        k = 4 / 3 if upi == 72 else 1.0
        pdf_path.write_bytes(page.pdf(width=f'{w * k / 96:.5f}in', height=f'{h * k / 96 + 0.0002:.5f}in', scale=k,
                                      print_background=True,
                                      margin={'top': '0', 'right': '0', 'bottom': '0', 'left': '0'}, page_ranges='1'))
        browser.close()
    return 'chrome'


def render_rsvg(svg_path, png_path, pdf_path, dpi):
    import subprocess
    subprocess.run(['rsvg-convert', '-d', str(dpi), '-p', str(dpi), '-b', 'white', '-o', str(png_path), str(svg_path)], check=True)
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', str(pdf_path), str(svg_path)], check=True)
    return 'rsvg-convert'


def render_cairosvg(svg_path, png_path, pdf_path, dpi):
    import cairosvg
    cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), dpi=dpi, scale=dpi / 72, background_color='white')
    cairosvg.svg2pdf(url=str(svg_path), write_to=str(pdf_path))
    return 'cairosvg'


def render_pymupdf(svg_path, png_path, pdf_path, dpi):
    import pymupdf as fitz
    pdf_bytes = fitz.open(str(svg_path)).convert_to_pdf()
    pdf_path.write_bytes(pdf_bytes)
    png_path.write_bytes(fitz.open('pdf', pdf_bytes)[0].get_pixmap(dpi=dpi, alpha=False).tobytes('png'))
    return 'pymupdf (không hỗ trợ nét đứt và vị trí từng ký tự)'


def write(root):
    body = ET.tostring(root, encoding='unicode')
    svg_path = OUT / 'fig.svg'
    svg_path.write_text('<?xml version="1.0" encoding="utf-8"?>\n' + body + '\n', encoding='utf-8')
    w, h, upi = _css_size()
    dpi = PNG_DPI
    while (w / upi) * (h / upi) * dpi * dpi > 40e6 and dpi > 72:
        dpi -= 25
    errors = []
    for backend in (render_chrome, render_rsvg, render_cairosvg, render_pymupdf):
        try:
            used = backend(svg_path, OUT / 'fig.png', OUT / 'fig.pdf', dpi)
            print(f'wrote fig.svg, fig.pdf, fig.png ({dpi} dpi) bằng {used}')
            return used
        except Exception as e:  # thử renderer kế tiếp
            errors.append(f'{backend.__name__}: {e}')
            print(f'[{backend.__name__}] lỗi, thử renderer kế tiếp: {str(e)[:200]}')
    raise SystemExit('Không render được PNG/PDF:\n' + '\n'.join(errors))


if __name__ == '__main__':
    write(build())
