"""Research comparison for the configurable multiclass, opt-in classroom experiment."""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectFromModel


def train(refs):
    keys = tuple(refs)
    if len(keys) < 2 or any(len(refs[k]) < 5 for k in keys):
        raise ValueError('Collect five references for each experimental class first.')
    x = np.asarray([r for k in keys for r in refs[k]])
    y = np.asarray([k for k in keys for r in refs[k]])
    selector = SelectFromModel(RandomForestClassifier(n_estimators=120, random_state=42, class_weight='balanced'), threshold='mean').fit(x,y)
    model = RandomForestClassifier(n_estimators=180, random_state=43, class_weight='balanced').fit(selector.transform(x),y)
    return selector, model


def infer(feature, fitted):
    selector, model = fitted
    p = model.predict_proba(selector.transform(np.asarray(feature).reshape(1,-1)))[0]
    scores = {str(k):float(v) for k,v in zip(model.classes_,p)}
    order = sorted(scores,key=scores.get,reverse=True)
    return order[0],scores,scores[order[0]]-scores[order[1]]


def interval(correct, total):
    if not total: return (0.,1.)
    p=correct/total; z=1.96; d=1+z*z/total
    center=(p+z*z/(2*total))/d
    half=z*np.sqrt(p*(1-p)/total+z*z/(4*total*total))/d
    return max(0.,center-half), min(1.,center+half)
